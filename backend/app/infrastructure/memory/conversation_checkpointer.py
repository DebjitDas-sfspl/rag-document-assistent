
import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver

from app.infrastructure.settings import settings


class ConversationCheckpointer:

    def __init__(self):
        self.connection = None
        self.checkpointer = None

    def initialize(self):

        self.connection = sqlite3.connect(
            settings.CONVERSATION_DB_PATH,
            check_same_thread=False
        )

        self.checkpointer = SqliteSaver(self.connection)

        self.checkpointer.setup()

        return self.checkpointer

    def close(self):

        if self.connection:
            self.connection.close()
            self.connection = None
            self.checkpointer = None
