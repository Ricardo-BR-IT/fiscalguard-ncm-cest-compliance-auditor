# FiscalGuard: NCM-CEST Compliance Auditor (BLING)

Automatiza a auditoria preventiva de tributação cruzando o NCM do produto com a tabela vigente de CEST e alíquotas de ICMS-ST, bloqueando a emissão de notas fiscais com erros de enquadramento que geram multas ou rejeições na SEFAZ.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/bling/fiscalguard-ncm-cest-compliance-auditor
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/bling/fiscalguard-ncm-cest-compliance-auditor/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/bling/fiscalguard-ncm-cest-compliance-auditor`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/fiscalguard-ncm-cest-compliance-auditor/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
