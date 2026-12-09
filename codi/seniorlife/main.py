"""Punt d'entrada:  uvicorn seniorlife.main:app --reload"""
import logging

from seniorlife.app import crear_app

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(name)s  %(message)s")

app = crear_app()
