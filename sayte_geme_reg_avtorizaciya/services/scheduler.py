from services.production import produce_resources
from services.movement import update_moving_armies

def init_scheduler(scheduler):
    scheduler.add_job(produce_resources, trigger="interval", seconds=60)
    scheduler.add_job(update_moving_armies, trigger="interval", seconds=1)
