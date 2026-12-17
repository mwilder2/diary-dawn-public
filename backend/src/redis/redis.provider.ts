import { Injectable } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { Redis } from 'ioredis';

@Injectable()
export class RedisClient {
    private readonly redisClient: Redis;

    constructor(private readonly config: ConfigService) {
            this.redisClient = new Redis({
            host: this.config.get<string>('REDIS_HOST') ?? 'redis',
            port: Number(this.config.get<string>('REDIS_PORT') ?? '6379'),
            });
    }

    public getRedisClient(): Redis {
        return this.redisClient;
    }
}


