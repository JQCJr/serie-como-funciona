import logging
import sys

logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                    format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("extrato")

log.debug("lendo %s", "compras.json")
log.info("%d compras lidas", 4)
log.warning("categoria desconhecida: %s", "Chá")
log.setLevel(logging.DEBUG)
log.debug("agora o detalhe aparece")
