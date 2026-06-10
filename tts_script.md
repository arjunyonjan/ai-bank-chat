We built a banking AI bot with three models working together. First we set up the project with 55 training samples covering 18 intents and 14 entity types. 

We used GLiClass for intent classification and GLiNER for entity extraction — both zero-shot at first. Then we fine-tuned SBERT and later GLiNER on our own data. 

We added a confidence fallback and upgraded GLiClass from the edge to the base model for better accuracy. 

The bot now correctly identifies intents like CEO info or card loss, extracts entities like positions and organizations with near-perfect confidence, and retrieves relevant knowledge to answer banking questions.
