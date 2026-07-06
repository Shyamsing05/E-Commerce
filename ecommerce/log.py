import logging
logging.basicConfig(level=logging.INFO,filename ="log.log", filemode="w",
                    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

#logger = logging.getLogger(__name__)
logging.debug("debug message")
logging.info("info message")
logging.warning("warning message")
logging.error("error message")
logging.critical("critical message")

