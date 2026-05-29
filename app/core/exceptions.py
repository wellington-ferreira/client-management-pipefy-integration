class ClientAlreadyExistsException(Exception):
    def __init__(self, detail: str = "Client with this email already exists."):
        self.detail = detail


class ClientNotFoundException(Exception):
    def __init__(self, detail: str = "Client not found."):
        self.detail = detail


class DuplicateWebhookEventException(Exception):
    def __init__(self, detail: str = "Webhook event already processed."):
        self.detail = detail