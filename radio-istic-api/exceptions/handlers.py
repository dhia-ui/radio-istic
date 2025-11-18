"""Custom exception handlers for the API"""

class NoDataFound(Exception):
    """Exception raised when no data is found in database"""
    def __init__(self, message: str = "No data found"):
        self.message = message
        super().__init__(self.message)


class UniqueViolation(Exception):
    """Exception raised when unique constraint is violated"""
    def __init__(self, message: str = "Duplicate entry"):
        self.message = message
        super().__init__(self.message)


class DatabaseError(Exception):
    """Exception raised for general database errors"""
    def __init__(self, message: str = "Database error occurred"):
        self.message = message
        super().__init__(self.message)


class AuthenticationError(Exception):
    """Exception raised for authentication failures"""
    def __init__(self, message: str = "Authentication failed"):
        self.message = message
        super().__init__(self.message)


class AuthorizationError(Exception):
    """Exception raised for authorization failures"""
    def __init__(self, message: str = "Not authorized"):
        self.message = message
        super().__init__(self.message)
