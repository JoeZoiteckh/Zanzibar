import logging


def setup_logger(name, log_file, log_lvl=logging.INFO):
    
    logger = logging.getLogger(name)
    logger.setLevel(log_lvl)
    
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s', datefmt="%Y-%m-%d %H:%M:%S")
    file_handler.setFormatter(formatter)
    
    # Prevent duplicate handlers
    if not logger.hasHandlers():
        logger.addHandler(file_handler)

    return logger