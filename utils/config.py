import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Logger configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

class Config:
    """Configuration class to manage environment variables and settings."""
    
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    OPENMETEO_URL = "https://api.open-meteo.com/v1/forecast"
    
    # Model settings
    LLM_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct" 

    @classmethod
    def validate(cls):
        """Validate that all required environment variables are set."""
        required_vars = [
            ("GROQ_API_KEY", cls.GROQ_API_KEY),
        ]
        
        missing = [name for name, value in required_vars if not value]
        
        if missing:
            error_msg = f"Missing required environment variables: {', '.join(missing)}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.info("Configuration validated successfully.")
