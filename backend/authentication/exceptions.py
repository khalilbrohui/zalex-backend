class CustomValidationError(Exception):
    def __init__(self, detail, status_code):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code

    def __str__(self):
        return str(self.detail)
