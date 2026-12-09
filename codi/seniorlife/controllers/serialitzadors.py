"""Converteix objectes del domini a diccionaris JSON."""
from seniorlife.models.alerta import (
    Alerta, AlertaCuidador, AlertaPersonalMedic, AlertaServeisUrgencia,
)
from seniorlife.models.llindar import Llindar
from seniorlife.models.mesura import Mesura


def mesura_a_dict(m: Mesura) -> dict:
    return {"numero_serie": m.numero_serie, "constant_nom": m.constant_nom,
            "data_hora": m.data_hora.isoformat(), "data_legacy": m.data_legacy(),
            "valors": list(m.valors), "unitats": m.unitats}


def llindar_a_dict(ll: Llindar) -> dict:
    return {"id_llindar": ll.id_llindar, "nom": ll.nom, "constant_nom": ll.constant_nom,
            "nivell_minim": ll.nivell_minim, "nivell_maxim": ll.nivell_maxim,
            "unitats": ll.unitats, "nivell_risc": ll.nivell_risc.name, "actiu": ll.actiu}


def alerta_a_dict(a: Alerta) -> dict:
    d = {"id_alerta": a.id_alerta, "tipus": a.tipus, "nivell_risc": a.nivell_risc.name,
         "estat": a.estat.value, "telefon_contacte": a.telefon_contacte,
         "data_generacio": a.data_generacio.isoformat(),
         "data_confirmacio": a.data_confirmacio.isoformat() if a.data_confirmacio else None,
         "mesura": mesura_a_dict(a.mesura)}
    if isinstance(a, AlertaServeisUrgencia):
        d.update(necessita_ambulancia=a.necessita_ambulancia,
                 codi_historia_clinica=a.codi_historia_clinica)
    elif isinstance(a, AlertaPersonalMedic):
        d.update(clau_acces_temporal=a.clau_acces_temporal,
                 data_caducitat_clau=a.data_caducitat_clau.isoformat(),
                 missatge_descriptiu=a.missatge_descriptiu)
    elif isinstance(a, AlertaCuidador):
        d.update(id_cuidador=a.id_cuidador, missatge_instruccions=a.missatge_instruccions)
    return d
