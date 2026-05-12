#!/usr/bin/env python3
"""
Form Tester - Automated Contact Form Testing Tool
Author: Esteban Selvaggi
Website: https://selvaggiesteban.dev
Repository: https://github.com/selvaggiesteban/form-tester.git
"""

import asyncio
import os
from typing import Dict, List, Optional
import click

from src.shared import (
    EVIDENCE_DIR, DOMAINS_FILE, DomainTask, FormData, SMTPSender, 
    FormSubmitter, evidence_logger, log, stats
)

async def _run_pipeline(tasks: List[DomainTask]):
    from src.pipeline_runner import PipelineRunner
    from playwright.async_api import async_playwright
    
    runner = PipelineRunner()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        results = await runner.run(
            tasks=tasks, 
            stats=stats, 
            evidence_logger=evidence_logger, 
            form_submitter=FormSubmitter(browser), 
            smtp_sender=SMTPSender(browser)
        )
        await browser.close()
    return results

@click.group()
def cli(): pass

@cli.command()
@click.option("--domain", "-d")
def process(domain: Optional[str]):
    if domain:
        tasks = [DomainTask(domain)]
    else:
        # Importación tardía para evitar colisiones
        from src.shared import load_domains
        tasks = load_domains()

    if not tasks:
        click.echo("⚠️ No hay dominios para procesar")
        return

    click.echo(f"📋 Procesando {len(tasks)} dominio(s) en modo pipeline...")
    results = asyncio.run(_run_pipeline(tasks))
    
    click.echo(f"\n✅ Pipeline completado")
    click.echo(f"Crawler: {results['crawler']['processed']}/{results['crawler']['total']}")
    click.echo(f"Sender: {results['sender']['successful']}/{results['sender']['processed']} exitosos")

if __name__ == "__main__":
    cli()
