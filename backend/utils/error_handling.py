from typing import Any, Dict, List, Optional, Type, Union
from fastapi import HTTPException, status
import logging

from .logging_utils import get_logger

logger = get_logger(__name__)


class BaseAppException(Exception):
    """Base exception class for application-specific exceptions."""
    
    def __init__(self, message: str, status_code: int = 500, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ResourceNotFoundException(BaseAppException):
    """Exception raised when a requested resource is not found."""
    
    def __init__(self, resource_type: str, resource_id: str, details: Optional[Dict[str, Any]] = None):
        message = f"{resource_type} with ID '{resource_id}' not found"
        super().__init__(message, status_code=status.HTTP_404_NOT_FOUND, details=details)


class ValidationException(BaseAppException):
    """Exception raised when input validation fails."""
    
    def __init__(self, message: str, validation_errors: Optional[Dict[str, List[str]]] = None):
        details = {"validation_errors": validation_errors or {}}
        super().__init__(message, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, details=details)


class AuthorizationException(BaseAppException):
    """Exception raised when a user is not authorized to perform an action."""
    
    def __init__(self, message: str = "Not authorized", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=status.HTTP_403_FORBIDDEN, details=details)


class AuthenticationException(BaseAppException):
    """Exception raised when authentication fails."""
    
    def __init__(self, message: str = "Authentication failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=status.HTTP_401_UNAUTHORIZED, details=details)


class RateLimitException(BaseAppException):
    """Exception raised when a rate limit is exceeded."""
    
    def __init__(self, message: str = "Rate limit exceeded", retry_after: Optional[int] = None, details: Optional[Dict[str, Any]] = None):
        details = details or {}
        if retry_after is not None:
            details["retry_after"] = retry_after
        super().__init__(message, status_code=status.HTTP_429_TOO_MANY_REQUESTS, details=details)


class ServiceUnavailableException(BaseAppException):
    """Exception raised when a service is unavailable."""
    
    def __init__(self, service_name: str, details: Optional[Dict[str, Any]] = None):
        message = f"Service '{service_name}' is currently unavailable"
        super().__init__(message, status_code=status.HTTP_503_SERVICE_UNAVAILABLE, details=details)


class ExternalAPIException(BaseAppException):
    """Exception raised when an external API call fails."""
    
    def __init__(self, api_name: str, message: str, status_code: int = 500, details: Optional[Dict[str, Any]] = None):
        details = details or {}
        details["api_name"] = api_name
        super().__init__(message, status_code=status_code, details=details)


class WorkflowException(BaseAppException):
    """Exception raised when a workflow execution fails."""
    
    def __init__(self, workflow_id: str, message: str, node_id: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        details = details or {}
        details["workflow_id"] = workflow_id
        if node_id:
            details["node_id"] = node_id
        super().__init__(message, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, details=details)


class AgentExecutionException(BaseAppException):
    """Exception raised when an agent execution fails."""
    
    def __init__(self, agent_id: str, message: str, details: Optional[Dict[str, Any]] = None):
        details = details or {}
        details["agent_id"] = agent_id
        super().__init__(message, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, details=details)


class FileProcessingException(BaseAppException):
    """Exception raised when file processing fails."""
    
    def __init__(self, file_name: str, message: str, details: Optional[Dict[str, Any]] = None):
        details = details or {}
        details["file_name"] = file_name
        super().__init__(message, status_code=status.HTTP_400_BAD_REQUEST, details=details)


class DatabaseException(BaseAppException):
    """Exception raised when a database operation fails."""
    
    def __init__(self, message: str, operation: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        details = details or {}
        if operation:
            details["operation"] = operation
        super().__init__(message, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, details=details)


class ConfigurationException(BaseAppException):
    """Exception raised when there is a configuration error."""
    
    def __init__(self, message: str, config_key: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        details = details or {}
        if config_key:
            details["config_key"] = config_key
        super().__init__(message, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, details=details)


def handle_exception(exception: Exception) -> HTTPException:
    """Convert application exceptions to FastAPI HTTPExceptions.
    
    Args:
        exception: The exception to handle
        
    Returns:
        An HTTPException that can be raised by FastAPI
    """
    if isinstance(exception, BaseAppException):
        # Log the exception with details
        logger.error(
            f"{type(exception).__name__}: {exception.message}", 
            extra={"details": exception.details}
        )
        # Return an HTTPException with the appropriate status code and details
        return HTTPException(
            status_code=exception.status_code,
            detail={
                "message": exception.message,
                "details": exception.details
            }
        )
    else:
        # For unexpected exceptions, log the full traceback
        logger.exception("Unexpected exception occurred")
        # Return a generic 500 error
        return HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "message": "An unexpected error occurred",
                "details": {"error_type": type(exception).__name__}
            }
        )


def exception_to_response(exception: Exception) -> Dict[str, Any]:
    """Convert an exception to a standardized response dictionary.
    
    Args:
        exception: The exception to convert
        
    Returns:
        A dictionary with error details
    """
    if isinstance(exception, BaseAppException):
        return {
            "success": False,
            "error": {
                "type": type(exception).__name__,
                "message": exception.message,
                "details": exception.details
            }
        }
    else:
        return {
            "success": False,
            "error": {
                "type": "UnexpectedError",
                "message": str(exception),
                "details": {"error_type": type(exception).__name__}
            }
        }


def get_exception_class(error_type: str) -> Type[BaseAppException]:
    """Get the exception class based on the error type.
    
    Args:
        error_type: The type of error
        
    Returns:
        The corresponding exception class
    """
    exception_map = {
        "resource_not_found": ResourceNotFoundException,
        "validation": ValidationException,
        "authorization": AuthorizationException,
        "authentication": AuthenticationException,
        "rate_limit": RateLimitException,
        "service_unavailable": ServiceUnavailableException,
        "external_api": ExternalAPIException,
        "workflow": WorkflowException,
        "agent_execution": AgentExecutionException,
        "file_processing": FileProcessingException,
        "database": DatabaseException,
        "configuration": ConfigurationException
    }
    
    return exception_map.get(error_type, BaseAppException)