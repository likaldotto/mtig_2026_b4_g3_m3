import pytest

from cheapgpt.support.excuses import Customer, ExcuseService


def _generate(plan, months, service, severity, days_down):
    customer = Customer(name="Ana", plan=plan, months_as_customer=months)
    return ExcuseService().generate(customer, service, severity, days_down)


def test_full_excuse_text():
    excuse = _generate("gratis", 0, "chat", "grave", 3)
    assert excuse.text == (
        "Estimado/a Ana: el chat esta caido hace 3 dia(s) porque el practicante hizo "
        "push directo a main. Por ser plan gratis, lo arreglaremos en 44 dias habiles. "
        "Compensacion: un sticker de cheapGPT."
    )


def test_apocalyptic_outage_adds_alert_prefix():
    excuse = _generate("premium_economico", 12, "reclamos", "apocaliptica", 2)
    assert excuse.text.startswith("ALERTA MAXIMA: Estimado/a Ana: el sistema de reclamos esta caido")


@pytest.mark.parametrize(
    "plan, months, service, severity, days_down, repair_days",
    [
        ("barato", 5, "planes", "leve", 0, 4),
        ("barato", 0, "planes", "leve", 0, 6),  # cliente nuevo: espera más
        ("premium_economico", 3, "chat", "leve", 1, 3),  # chat leve: sin día extra
        ("barato", 24, "planes", "grave", 0, 14),  # grave fuera del chat: sin día extra
        ("premium_economico", 12, "reclamos", "apocaliptica", 2, 32),
    ],
)
def test_repair_days(plan, months, service, severity, days_down, repair_days):
    assert _generate(plan, months, service, severity, days_down).repair_days == repair_days


@pytest.mark.parametrize(
    "plan, months, compensation",
    [
        ("premium_economico", 12, "un mes gratis (de un plan que ya es casi gratis)"),
        ("premium_economico", 11, "una disculpa escrita a mano"),
        ("barato", 24, "un sticker de cheapGPT autografiado"),
        ("gratis", 23, "un sticker de cheapGPT"),
    ],
)
def test_compensation(plan, months, compensation):
    assert _generate(plan, months, "chat", "leve", 0).compensation == compensation

def test_apocalyptic_outage_doubles_compensation():
    excuse = _generate("gratis", 0, "chat", "apocaliptica", 2)
    assert excuse.compensation == "un sticker de cheapGPT (x2, por apocalipsis)"

@pytest.mark.parametrize(
    "plan, service, severity, days_down",
    [
        ("gratis", "correo", "leve", 0),
        ("gratis", "chat", "catastrofica", 0),
        ("gratis", "chat", "leve", -1),
        ("platino", "chat", "leve", 0),
    ],
)
def test_invalid_input_raises_value_error(plan, service, severity, days_down):
    with pytest.raises(ValueError):
        _generate(plan, 0, service, severity, days_down)


def test_numbers_and_most_affected_service():
    service = ExcuseService()
    ana = Customer(name="Ana", plan="gratis", months_as_customer=0)
    assert service.most_affected_service() is None
    with pytest.raises(ValueError):
        service.generate(ana, "chat", "catastrofica", 0)  # una excusa inválida no cuenta
    assert service.generate(ana, "planes", "leve", 0).number == 1
    assert service.generate(ana, "chat", "leve", 0).number == 2
    service.generate(ana, "planes", "grave", 1)
    assert service.most_affected_service() == "planes"

<<<<<<< HEAD

@pytest.mark.parametrize(
    "days_down, compensation",
    [
        (8, "un sticker de cheapGPT + un mes de descuento"),  # más de una semana: con descuento
        (7, "un sticker de cheapGPT"),  # 7 días exactos: como antes
    ],
)
def test_long_outage_adds_discount(days_down, compensation):
    assert _generate("gratis", 0, "chat", "leve", days_down).compensation == compensation


def test_long_outage_appears_in_excuse_text():
    excuse = _generate("gratis", 0, "chat", "leve", 8)
    assert excuse.text.endswith("Compensacion: un sticker de cheapGPT + un mes de descuento.")
=======
def test_repeat_customer_gets_extra_compensation():
    service = ExcuseService()
    customer = Customer(name="Ana", plan="gratis", months_as_customer=5)

    first = service.generate(customer, "chat", "leve", 0)
    second = service.generate(customer, "planes", "grave", 1)

    assert first.compensation == "un sticker de cheapGPT"
    assert second.compensation == (
        "un sticker de cheapGPT (y otro mas, por cliente reincidente)"
    )

def test_different_customer_does_not_get_extra_compensation():
    service = ExcuseService()

    ana = Customer(name="Ana", plan="gratis", months_as_customer=5)
    pedro = Customer(name="Pedro", plan="gratis", months_as_customer=5)

    service.generate(ana, "chat", "leve", 0)
    excuse = service.generate(pedro, "planes", "leve", 0)

    assert excuse.compensation == "un sticker de cheapGPT"
>>>>>>> 7fa4581dfe516e14d5ca2a5ef24c355e0822cc36
