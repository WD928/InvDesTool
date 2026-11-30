"""Run without models, external packages, network access or GPU activity."""
from invdestool import get_model, list_models, load_model


def main():
    for model in list_models(task="CSP", runnable=True):
        print(model["id"], model["environment_profile"])
    print(get_model("diffcsp")["parameters"])
    model = load_model("diffcsp", download=False)
    plan = model.generate(compositions="Li2O", num_samples=2,
                          output_dir="run01", dry_run=True)
    print("Planned attempts:", len(plan["attempts"]))


if __name__ == "__main__":
    main()
