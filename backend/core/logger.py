import logging
import sys
import structlog
from .config import settings

def setup_logging():
    """
    Configure structlog and standard logging.
    """
    
    # Set the log level from settings
    level_name = settings.LOG_LEVEL.upper()
    log_level = getattr(logging, level_name, logging.INFO)

    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]

    if settings.ENVIRONMENT == "production":
        # Production processors (JSON)
        processors = shared_processors + [
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ]
        formatter_processor = structlog.processors.JSONRenderer()
    else:
        # Development processors (Pretty Console)
        processors = shared_processors + [
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.format_exc_info,
            structlog.processors.ConsoleRenderer(),
        ]
        formatter_processor = structlog.processors.ConsoleRenderer()

    # Configure structlog
    structlog.configure(
        processors=processors,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Configure standard logging to use structlog
    root_logger = logging.getLogger()
    # Reset handlers
    root_logger.handlers = []
            
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(structlog.stdlib.ProcessorFormatter(
        processor=formatter_processor,
        foreign_pre_chain=shared_processors,
    ))
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)

    # Silence noisy libraries
    # uvicorn.access is handled by our middleware, so we silence the default one to avoid duplicates if needed
    # But usually uvicorn needs to be configured to use this logger. 
    # For now, we allow error caching but silence access logs if we implement our own.
    logging.getLogger("uvicorn.access").disabled = True 

    return structlog.get_logger()

# Create a singleton logger instance
log = setup_logging()
