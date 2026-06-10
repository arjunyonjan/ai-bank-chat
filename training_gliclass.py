import json, torch
from gliclass import GLiClassModel
from transformers import AutoTokenizer
from gliclass.data_processing import GLiClassDataset, DataCollatorWithPadding, AugmentationConfig
from gliclass.training import TrainingArguments, Trainer

ALL_INTENTS = [
    "ceo_info", "chairman_info", "contact_info", "bank_history",
    "mobile_banking", "branch_info", "atm_info", "headquarters",
    "swift_code", "loan_query", "account_info", "remittance",
    "card_services", "card_loss", "account_opening", "complaint",
    "nri_services", "general"
]

if __name__ == "__main__":
    print("Loading GLiClass base...")
    model = GLiClassModel.from_pretrained("knowledgator/gliclass-base-v3.0")
    tokenizer = AutoTokenizer.from_pretrained("knowledgator/gliclass-base-v3.0")

    samples = []
    with open("data/training_data.jsonl") as f:
        for line in f:
            item = json.loads(line)
            samples.append({
                "text": item["query"],
                "all_labels": ALL_INTENTS,
                "true_labels": [item["intent"]]
            })

    val = samples[-5:]
    train = samples[:-5]
    print(f"Train: {len(train)}, Val: {len(val)}")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    train_dataset = GLiClassDataset(train, tokenizer, AugmentationConfig(enabled=False), {}, max_length=256, problem_type='multi_label_classification')
    val_dataset = GLiClassDataset(val, tokenizer, AugmentationConfig(enabled=False), {}, max_length=256, problem_type='multi_label_classification')
    collator = DataCollatorWithPadding(device=device)

    args = TrainingArguments(
        output_dir="models/gliclass-banking",
        learning_rate=5e-6,
        weight_decay=0.01,
        others_lr=1e-5,
        lr_scheduler_type="linear",
        per_device_train_batch_size=4,
        per_device_eval_batch_size=4,
        num_train_epochs=5,
        logging_steps=10,
        save_steps=50,
        save_total_limit=2,
        dataloader_num_workers=0,
        use_cpu=device == "cpu",
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        data_collator=collator,
    )
    trainer.train()
    trainer.save_model()
    print("Saved to models/gliclass-banking/")
