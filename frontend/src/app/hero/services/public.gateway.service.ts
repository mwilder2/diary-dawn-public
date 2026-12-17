// public-gateway.service.ts
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { io, Socket } from 'socket.io-client';
import { Subject, Observable, firstValueFrom } from 'rxjs';
import { Store } from '@ngrx/store';
import { environment } from '../../environments/environment';
import { PublicHero, Hero } from '../models/hero.models';
import { PlatformService } from '../../auth/services/platform.service';
import { TokenService } from '../../auth/services/token.service';
import { HeroState } from '../store/hero.reducer';
import { HeroActions } from '..';

@Injectable({ providedIn: 'root' })
export class PublicGateWayService {
  private socket?: Socket;
  private connecting: Promise<void> | null = null;   // prevent double-connect races
  private publicHeroSubject = new Subject<PublicHero[]>();
  private readonly PATH = '/public';                 // must match Nest gateway path
  private readonly CONNECT_TIMEOUT_MS = 7000;

  constructor(
    private platform: PlatformService,
    private heroStore: Store<HeroState>,
    private tokenService: TokenService,
    private http: HttpClient
  ) {}

  /** Make sure we have a stable sessionId persisted */
  private getOrCreateSessionId(): string {
    let id = this.tokenService.getSessionId();
    if (!id) {
      // Short, stable ID is fine; you can swap for crypto.randomUUID() if you prefer
      id = Math.random().toString(36).slice(2, 12);
      this.tokenService.saveSessionId(id);
    }
    return id;
  }

  /** Public: wait until socket is connected (safe to call many times) */
  async ensureConnected(): Promise<void> {
    if (!this.platform.getIsBrowser()) return; // SSR: do nothing
    if (this.socket?.connected) return;

    if (!this.connecting) {
      this.connecting = new Promise<void>((resolve, reject) => {
        const sessionId = this.getOrCreateSessionId();

        if (!this.socket) {
          const socketUrl = environment.baseUrl; // ex: https://diary.example.invalid
          this.socket = io(socketUrl, {
            path: this.PATH,
            query: { sessionId },
            transports: ['websocket', 'polling'],
            reconnection: true,
            reconnectionAttempts: Infinity,
            reconnectionDelay: 800,
            timeout: this.CONNECT_TIMEOUT_MS,
            withCredentials: true, // safe; nginx already forwards headers
            autoConnect: false,    // we’ll call open() explicitly
          });

          this.setupEventListeners();
        }

        const onConnect = () => {
          cleanup();
          resolve();
        };
        const onError = (err: any) => {
          cleanup();
          reject(err);
        };
        const onTimeout = setTimeout(() => {
          cleanup();
          reject(new Error('WS connect timeout'));
        }, this.CONNECT_TIMEOUT_MS + 1000);

        const cleanup = () => {
          this.socket?.off('connect', onConnect);
          this.socket?.off('connect_error', onError);
          clearTimeout(onTimeout);
          this.connecting = null;
        };

        this.socket!.once('connect', onConnect);
        this.socket!.once('connect_error', onError);
        this.socket!.open();
      });
    }

    return this.connecting;
  }

  /** Call once at app start / page load (optional if you always call ensureConnected) */
  connect(): void {
    // fire and forget; callers that need certainty should await ensureConnected()
    void this.ensureConnected();
  }

  private setupEventListeners(): void {
    if (!this.socket) return;

    this.socket.on('connect', () => {
      // connection established; room join happens server-side using the query param
      // you can log this if you want:
      // console.log('WS connected:', this.socket?.id, 'session:', this.tokenService.getSessionId());
    });

    this.socket.on('reconnect', () => {
      // On reconnect the query is resent; gateway will re-join the room
    });

    this.socket.on('public-hero', (publicHero: PublicHero[]) => {
      this.heroStore.dispatch(HeroActions.setIsHeroLoading({ isHeroLoading: false }));
      this.publicHeroSubject.next(publicHero);
    });
  }

  /** Observable for results */
  getPublicHeroObservable(): Observable<PublicHero[]> {
    return this.publicHeroSubject.asObservable();
  }

  /** Convenience: trigger public analysis AFTER we know the socket is ready */
  async triggerPublicAnalysis(payload: { text: string }): Promise<void> {
    this.heroStore.dispatch(HeroActions.setIsHeroLoading({ isHeroLoading: true }));

    await this.ensureConnected(); // <<< the key fix to avoid the race

    const sessionId = this.tokenService.getSessionId();
    // POST to your public endpoint (adjust URL to your real route)
    await firstValueFrom(
      this.http.post(`${environment.authUrl}generate-public-response`, {
        ...payload,
        sessionId,
      })
    );
  }

  /** Clean shutdown (call on logout or route destroy if needed) */
  async disconnect(): Promise<void> {
    if (!this.socket) return;

    try {
      const sessionId = this.tokenService.getSessionId();
      if (sessionId) {
        await firstValueFrom(
          this.http.post(`${environment.authUrl}end-session`, { sessionId })
        );
      }
    } catch {
      // swallow; best-effort
    } finally {
      this.socket.off(); // remove all handlers
      this.socket.disconnect();
      this.socket = undefined;
      this.connecting = null;
    }
  }
}
