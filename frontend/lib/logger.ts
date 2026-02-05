import pino from 'pino';

const isServer = typeof window === 'undefined';
const isDev = process.env.NODE_ENV === 'development';

export const logger = pino({
    name: 'memocards-frontend',
    level: process.env.NEXT_PUBLIC_LOG_LEVEL || 'info',
    transport: isServer && isDev
        ? {
            target: 'pino-pretty',
            options: {
                colorize: true,
                ignore: 'pid,hostname',
            },
        }
        : undefined,
    browser: {
        asObject: true,
    },
});
