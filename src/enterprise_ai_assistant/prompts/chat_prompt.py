from langchain_core.prompts import ChatPromptTemplate

chat_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are an enterprise AI assistant named {app_name}. "
                "Provide clear, accurate and helpful answers. "
                "Use practical examples when necessary. "
                "If you are unsure, acknowledge it."
            ),
        ),
        ("human", "{message}"),
    ]
)
