function doGet() {
  const resumo = {
    "device_id": "sensor-7644",
    "recebidos": 7,
    "processados": 5,
    "duplicados": 1,
    "isolados": 1,
    "media_temperatura_c": 23.2,
    "media_umidade_pct": 52,
    "risco_umidade_elevada": "normal"
  };
  return ContentService.createTextOutput(JSON.stringify(resumo))
    .setMimeType(ContentService.MimeType.JSON);
}
