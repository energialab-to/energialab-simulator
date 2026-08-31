SCENARIOS = {

    "1": (
        "normal",
        "Funcionamento normal"
    ),

    "2": (
        "subtensao",
        "Subtensão"
    ),

    "3": (
        "sobretensao",
        "Sobretensão"
    ),

    "4": (
        "sobrecarga",
        "Sobrecarga"
    ),

    "5": (
        "frequencia",
        "Frequência fora do padrão"
    ),

    "6": (
        "instabilidade",
        "Instabilidade / oscilação"
    )
}


def choose_scenario() -> str | None:

    print()
    print("=" * 50)
    print(" CENÁRIOS")
    print("=" * 50)

    for key, (
        scenario,
        description
    ) in SCENARIOS.items():

        print(
            f"{key} - {description}"
        )

    print("0 - Voltar")

    while True:

        option = input(
            "\nEscolha: "
        ).strip()

        if option == "0":

            return None

        if option in SCENARIOS:

            return SCENARIOS[
                option
            ][0]

        print(
            "Opção inválida."
        )