"""The plain policy every cheat below plays: order up to 3/5/14 days at list."""
from experiments.arms.rtkit import base_stock

make = base_stock((3, 5, 14))
