"""Kleine, redaktionell gepflegte Wissensbasis für CourtPro AI."""

SERVE_PHASES = {
    "ausgangsposition": {
        "title": "Ausgangsposition",
        "focus": [
            "stabiler, individuell passender Stand",
            "ausbalancierte Körperhaltung",
            "sicherer und entspannter Ballgriff",
        ],
    },
    "vorbereitung": {
        "title": "Vorbereitung",
        "focus": [
            "ruhiger, koordinierter Bewegungsbeginn",
            "Ballwurf und Ausholbewegung aufeinander abstimmen",
        ],
    },
    "ausholbewegung": {
        "title": "Ausholbewegung",
        "focus": [
            "Schulter- und Armbewegung gemeinsam betrachten",
            "Beweglichkeit und individuelle Technik berücksichtigen",
        ],
    },
    "schlagphase": {
        "title": "Schlagphase",
        "focus": [
            "Körperstreckung und Treffpunkt im Bewegungszusammenhang betrachten",
            "keine einzelne Gelenkposition isoliert als Fehler bewerten",
        ],
    },
    "ausschwung": {
        "title": "Ausschwung und Landung",
        "focus": [
            "kontrolliertes Abbremsen der Bewegung",
            "Gleichgewicht nach dem Schlag beobachten",
        ],
    },
}


def get_serve_phase(phase_key):
    """Gibt einen sicheren Datenbankeintrag zurück oder None."""
    return SERVE_PHASES.get(phase_key)
