import json
import torch
from gliner import GLiNER

def word_tokenize(text):
    return text.split()

def find_entity_span(tokens, entity_text):
    words = entity_text.split()
    for i in range(len(tokens) - len(words) + 1):
        if tokens[i:i+len(words)] == words:
            return i, i + len(words) - 1
    return None, None

if __name__ == "__main__":
    print("Loading GLiNER small...")
    model = GLiNER.from_pretrained("urchade/gliner_small")

    samples = []
    with open("data/training_data.jsonl") as f:
        for line in f:
            samples.append(json.loads(line))

    train_data = []
    skipped = 0
    for item in samples:
        tokens = word_tokenize(item["query"])
        ner = []
        for e in item.get("entities", []):
            s, e_idx = find_entity_span(tokens, e["text"])
            if s is not None:
                ner.append([s, e_idx, e["type"]])
            else:
                skipped += 1
        train_data.append({"tokenized_text": tokens, "ner": ner})

    print(f"Converted {len(train_data)} samples ({skipped} spans not found)")

    val_data = train_data[-5:]
    train_data = train_data[:-5]
    print(f"Training: {len(train_data)}, Validation: {len(val_data)}")

    print("Fine-tuning GLiNER (500 steps)...")
    trainer = model.train_model(
        train_dataset=train_data,
        eval_dataset=val_data,
        output_dir="models/gliner-banking",
        max_steps=500,
        learning_rate=5e-6,
        others_lr=1e-5,
        per_device_train_batch_size=4,
        save_steps=100,
        save_total_limit=2,
        dataloader_num_workers=0,
        use_cpu=not torch.cuda.is_available(),
    )
    trainer.save_model()
    print("Saved to models/gliner-banking/")
