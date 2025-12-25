class FakeUsage:
    def __init__(self):
        self.prompt_token_count = 10
        self.candidates_token_count = 20


class FakeResponse:
    def __init__(self, text: str):
        self.text = text
        self.usage_metadata = FakeUsage()