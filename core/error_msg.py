from gitlab import GitlabError


class ErrorMessage:
    @staticmethod
    def get_error_message(error) -> str:
        if isinstance(error, GitlabError):
            return error.error_message
        return str(error)
