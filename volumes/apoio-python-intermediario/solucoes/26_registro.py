import logging
import sys

logging.basicConfig(level=logging.WARNING, stream=sys.stdout,
                    format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

def somar(textos):
    total = 0
    for pos, texto in enumerate(textos, 1):
        try:
            total += int(texto)
        except ValueError:
            log.warning("item %d ignorado: %r", pos, texto)
    log.info("total calculado: %d", total)
    return total

print(somar(["650", "seis", "480"]))
