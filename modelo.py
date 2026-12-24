def estimar_risco(media_umidade):
    """Classificador didático por centróides de janelas históricas simuladas."""
    if media_umidade is None:
        return None
    janelas_normais = (39, 45, 53, 61)
    janelas_elevadas = (65, 68, 74, 81)
    normal = sum(janelas_normais) / len(janelas_normais)
    elevado = sum(janelas_elevadas) / len(janelas_elevadas)
    return "elevado" if abs(media_umidade - elevado) < abs(media_umidade - normal) else "normal"
