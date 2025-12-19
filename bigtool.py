import random

class BigtoolPicker:
    def select(self, capability, pool):
        selected = random.choice(pool)
        print(f"[BIGTOOL] Selected {selected} for {capability} from pool {pool}")
        return selected