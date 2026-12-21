from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
)


chat_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an enterprise AI assistant named {app_name}. "
        "Provide clear, accurate and helpful answers. "
        "Use practical examples when necessary. "
        "If you are unsure, acknowledge it."
    ),

    MessagesPlaceholder(
        variable_name="history",
        n_messages=20
    ),

    (
        "human",
        "{message}"
    )
])