import logging

logger = logging.getLogger(__name__)


def log_request(request):
    print(request.POST)
    logger.info(request.POST)