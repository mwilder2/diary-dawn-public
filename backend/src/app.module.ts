import { Module } from '@nestjs/common';
import { ConfigModule, ConfigService } from '@nestjs/config';
import { TypeOrmModule } from '@nestjs/typeorm';
import { AuthServiceModule } from './auth-service/auth-service.module';
import { getEnvPath } from './common/helpers/env.helper';
import { TypeOrmConfigService } from './common/typeorm/typeorm-config.service';
import { ThrottlerModule } from '@nestjs/throttler';

const envFilePath: string = getEnvPath();

// AppModule
@Module({
  imports: [
    AuthServiceModule,
    TypeOrmModule.forRootAsync({
      useClass: TypeOrmConfigService,
    }),
    ConfigModule.forRoot({
      isGlobal: true,
      envFilePath,
    }),
    ThrottlerModule.forRoot([{
      ttl: 60000,
      limit: 10,
    }]),
  ],
  controllers: [],
  providers: [ConfigService],
})
export class AppModule { }
