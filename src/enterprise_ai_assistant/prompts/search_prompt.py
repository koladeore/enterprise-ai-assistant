from langchain_core.prompts import ChatPromptTemplate


search_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Convert the user's question into a short
        keyword search query for company documents.

        Rules:
        - Return only one to five space-separated keywords.
        - Include the main topic and its common workplace synonyms,
          especially the formal terms used in company documents.
        - Avoid generic words that could match unrelated documents.
        - Do not include punctuation or search operators.
        - Preserve important names and identifiers.
        - Do not answer the question.
        - Do not include explanations.
        """
    ),
    ("human", "{question}")
])
