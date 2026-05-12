import asyncio
from .shared import log_result, stats

class SenderWorker:
    def __init__(self, queue=None, browser=None, rate_limiter=None, form_submitter=None, smtp_sender=None):
        self.queue = queue
        self.browser = browser
        self.rate_limiter = rate_limiter
        self.form_submitter = form_submitter
        self.smtp_sender = smtp_sender

    async def run(self, stats_obj, evidence_logger):
        while not self.queue.all_done():
            try:
                item = await asyncio.wait_for(self.queue.get(), timeout=1.0)
                domain = item.task.domain
                evidence_logger.log(f'[OK] Iniciando fase de envio para {domain}')
                
                # VALIDACION DE FORMULARIOS ENCONTRADOS
                if not item.forms:
                    evidence_logger.log(f'[INFO] No se encontraron formularios en {domain}. Intentando fallback...')
                    # Aqui podriamos llamar a self.smtp_sender.send_email si hubiera un email captado
                    log_result(domain, "FORM_SUBMIT", "SKIPPED", "NO_FORM_FOUND")
                    stats.increment(success=False)
                else:
                    # Intentar envio real usando el primer formulario encontrado
                    success, msg, evidence = await self.form_submitter.submit_form(item.forms[0])
                    if success:
                        evidence_logger.log(f'[OK] Formulario enviado con exito a {domain}')
                        log_result(domain, "FORM_SUBMIT", "SUCCESS", "FORM_SUBMITTED_SUCCESS")
                        stats.increment(success=True)
                    else:
                        evidence_logger.log(f'[FAIL] Error en {domain}: {msg}')
                        stats.increment(success=False)
                
                self.queue.task_done()
            except asyncio.TimeoutError: continue
            except Exception as e:
                print(f"Error Sender: {e}")
                if not self.queue.empty(): self.queue.task_done()
