import logging
import os
import sys
import time
from datetime import datetime
from functools import wraps
from typing import Any, Callable, Dict, Optional, TypeVar, cast

# Type variable for generic function
F = TypeVar('F', bound=Callable[..., Any])

# Configure the root logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# Create logs directory if it doesn't exist
os.makedirs('logs', exist_ok=True)

# Add file handler to root logger
file_handler = logging.FileHandler(f'logs/app_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logging.getLogger().addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """Get a logger with the specified name.
    
    Args:
        name: The name of the logger
        
    Returns:
        A configured logger instance
    """
    logger = logging.getLogger(name)
    return logger


def log_execution_time(func: F) -> F:
    """Decorator to log the execution time of a function.
    
    Args:
        func: The function to decorate
        
    Returns:
        The decorated function
    """
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger = get_logger(func.__module__)
        start_time = time.time()
        logger.debug(f"Starting execution of {func.__name__}")
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        logger.debug(f"Finished execution of {func.__name__} in {execution_time:.4f} seconds")
        return result
    return cast(F, wrapper)


def log_agent_execution(agent_name: str, task_type: str) -> Callable[[F], F]:
    """Decorator to log agent execution details.
    
    Args:
        agent_name: The name of the agent
        task_type: The type of task being executed
        
    Returns:
        A decorator function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            logger = get_logger(f"agent.{agent_name}")
            task_id = kwargs.get('task_id', 'unknown')
            logger.info(f"Starting {task_type} task (ID: {task_id})")
            try:
                result = func(*args, **kwargs)
                logger.info(f"Completed {task_type} task (ID: {task_id})")
                return result
            except Exception as e:
                logger.error(f"Error in {task_type} task (ID: {task_id}): {str(e)}", exc_info=True)
                raise
        return cast(F, wrapper)
    return decorator


def log_api_call(endpoint: str) -> Callable[[F], F]:
    """Decorator to log API call details.
    
    Args:
        endpoint: The API endpoint being called
        
    Returns:
        A decorator function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            logger = get_logger("api")
            logger.info(f"API call to {endpoint}")
            try:
                result = func(*args, **kwargs)
                logger.info(f"API call to {endpoint} completed successfully")
                return result
            except Exception as e:
                logger.error(f"API call to {endpoint} failed: {str(e)}", exc_info=True)
                raise
        return cast(F, wrapper)
    return decorator


def log_workflow_execution(workflow_id: str) -> Callable[[F], F]:
    """Decorator to log workflow execution details.
    
    Args:
        workflow_id: The ID of the workflow being executed
        
    Returns:
        A decorator function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            logger = get_logger("workflow")
            logger.info(f"Starting execution of workflow {workflow_id}")
            try:
                result = func(*args, **kwargs)
                logger.info(f"Completed execution of workflow {workflow_id}")
                return result
            except Exception as e:
                logger.error(f"Error in workflow {workflow_id}: {str(e)}", exc_info=True)
                raise
        return cast(F, wrapper)
    return decorator


def log_error(logger: logging.Logger, error: Exception, context: Optional[Dict[str, Any]] = None) -> None:
    """Log an error with additional context.
    
    Args:
        logger: The logger to use
        error: The exception that occurred
        context: Additional context information
    """
    error_message = f"Error: {str(error)}"
    if context:
        error_message += f" Context: {context}"
    logger.error(error_message, exc_info=True)


def setup_agent_logger(agent_name: str) -> logging.Logger:
    """Set up a logger specifically for an agent.
    
    Args:
        agent_name: The name of the agent
        
    Returns:
        A configured logger instance
    """
    logger = logging.getLogger(f"agent.{agent_name}")
    
    # Create agent-specific log directory
    agent_log_dir = f"logs/agents/{agent_name}"
    os.makedirs(agent_log_dir, exist_ok=True)
    
    # Add agent-specific file handler
    agent_file_handler = logging.FileHandler(
        f"{agent_log_dir}/{agent_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )
    agent_file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(agent_file_handler)
    
    return logger