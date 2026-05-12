import asyncio
import logging
from typing import List, Any

# Importamos la cola y métricas del núcleo compartido
from .shared import PipelineQueue, stats, evidence_logger, FormSubmitter, SMTPSender
# Importamos los trabajadores de sus archivos originales
from .crawler_worker import CrawlerWorker
from .sender_worker import SenderWorker

logger = logging.getLogger(__name__)

class PipelineRunner:
    def __init__(self):
        self.queue = PipelineQueue()
        self.crawler = CrawlerWorker(self.queue)
        self.sender = None

    async def run(
        self,
        tasks: List[Any],
        stats: Any,
        evidence_logger: Any,
        form_submitter: Any,
        smtp_sender: Any,
    ) -> dict:
        self.sender = SenderWorker(
            queue=self.queue,
            form_submitter=form_submitter,
            smtp_sender=smtp_sender
        )

        logger.info(f"Iniciando pipeline para {len(tasks)} dominios")

        # Ejecutar crawler y sender en paralelo
        # El crawler llena la cola y el sender la consume
        crawler_results, sender_results = await asyncio.gather(
            self.crawler.run(tasks, stats, evidence_logger),
            self.sender.run(stats, evidence_logger)
        )

        return {
            "crawler": crawler_results,
            "sender": sender_results,
        }
