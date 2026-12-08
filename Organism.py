import time 
import random
import matplotlib.pyplot as plt

class Organism: #Define a blueprint for an organisms ( living thing)
    def __init__(self,x = 0 , y = 0, energy = 10, dna = None): #The "birth" method . It gives birth location on a 2D map, starting energy unless specified
        #these are organisms's internal state. "self" means a specific individual
        self.x = x 
        self.y = y
        self.energy = energy
        self.age = 0
        self.alive = True 
        self.dna = dna if dna else {"speed": 1, "repro_energy": 20, "vision": 1}

    def move(self,grid_size,food, threats=()):

        ''' 
        Random Motion
        for _ in range(self.dna["speed"]):
            dx = random.choice([-1,0,1]) #Picks a random horizontal step -1(left), 0(stay), 1(right)
            dy = random.choice([-1,0,1]) #Picks a random vertical step
            self.x = max(0, min(grid_size -1, self.x + dx)) #This is called "Clamping". If our grid is 10 size , valid coordinates are 0 to 9. This line stops organisms from walking past the grid
            self.y = max(0, min(grid_size -1, self.y + dy))
        '''

        for _ in range(self.dna["speed"]):
            danger = self.find_nearest_food(threats)
            target = None if danger else self.find_nearest_food(food)
            if danger:
                dx = -1 if danger[0] > self.x else (1 if danger[0] < self.x else 0)
                dy = -1 if danger[1] > self.y else (1 if danger[1] < self.y else 0)
            elif target:
                tx, ty = target
                dx = 1 if tx > self.x else (-1 if tx < self.x else 0)
                dy = 1 if ty > self.y else (-1 if ty < self.y else 0)
            else:
                dx = random.choice([-1,0,1]) 
                dy = random.choice([-1,0,1]) 
            self.x = max(0, min(grid_size -1, self.x + dx))
            self.y = max(0, min(grid_size -1, self.y + dy))

    def step(self): #step represent's one tick of time ( one second or one day acc. to us)
        if not self.alive: #if organisms is dead
            return
        self.age += 1
        cost  = 0.5 + (0.5 * self.dna["speed"]) + (0.2 * self.dna["vision"])
        # self.energy -= 0.5 + (0.5 * self.dna["speed"]) # Old energy use
        self.energy -= cost
        if self.energy <= 0:
            self.alive = False

    def reproduce(self):
        if self.alive and self.energy >= self.dna["repro_energy"]:
            self.energy /= 2
            child_dna = {
                "speed": max(1,self.dna["speed"] + random.choice([-1,0,0,1])),
                "repro_energy": max(8, self.dna["repro_energy"] + random.choice([-2,0,0,2])),
                "vision": max(0, self.dna["vision"] + random.choice([-1,0,0,1]))


            }
            # child = Organism(x = self.x, y = self.y, energy = self.energy) #Creates a new organisms at parent's location
            return Organism(x = self.x, y=self.y, energy=self.energy, dna=child_dna)
        return None

    def find_nearest_food(self, food):

        vision = self.dna["vision"] 
        if vision == 0:
            return None
        nearest = None
        best_dist = vision + 1
        for fx, fy in food:
            dist = max(abs(fx - self.x), abs(fy - self.y))
            if dist <= vision and dist < best_dist:
                best_dist = dist
                nearest = (fx,fy)

        return nearest

class Predator(Organism):

    def __init__(self, x=0, y=0, energy=10, dna=None):
        default_dna = {"speed": 1 , "repro_energy": 35, "vision": 2}
        super().__init__(x, y, energy, dna if dna else default_dna)

    def reproduce(self):

        if self.alive and self.energy >= self.dna["repro_energy"]:
            self.energy /= 2
            child_dna = {
                "speed": max(1, self.dna["speed"] + random.choice([-1,0,0,1])),
                "repro_energy": max(15, self.dna["repro_energy"] + random.choice([-1,0,0,1])),
                "vision": max(0,self.dna["vision"] + random.choice([-1,0,0,1]))
            }

            return Predator(x= self.x, y = self.y, energy = self.energy, dna= child_dna)
        return None

    def step(self):
            if not self.alive: 
                return
            self.age += 1
            cost  = 0.6 + (0.5 * self.dna["speed"]) + (0.2 * self.dna["vision"])
            self.energy -= cost
            if self.energy <= 0:
                self.alive = False

class World: #Defines the habitable world
    def __init__(self, size = 10, food_count = 15):
        self.size = size #sets the heoght and width of our square grid . Default size is 10*10 
        self.food = set() #A Python "set" stores unique items and lets us check if food is at a coordinate almost instantly. Each piece of food will be stored as an (x, y) coordinate pair (a tuple), like (3, 7).
        self.spawn_food(food_count) #Scatter the 15 pieces of food across the grid when world is created

    def spawn_food(self, count):
        for _ in range(count): #Repeats the loop count times. The underscore _ is a Python convention meaning "I don't need the loop counter number, just repeat this."
            fx = random.randint(0, self.size - 1)
            fy = random.randint(0, self.size - 1)
            self.food.add((fx,fy)) #Places that (fx, fy) food coordinate into our set. (Because it's a set, if two food items land on the exact same tile, it won't create a duplicate.)

    def display(self,organisms, predators=()):

        '''
        #For only prey population without predators ( Like L-V logistic model)
        positions = {(o.x, o.y) for o in organisms if o.alive}
        print("\n" + "-" *(self.size * 2 + 2))
        for y in range(self.size):
            row = "|"
            for x in range(self.size):
                if (x,y) in positions:
                    row += "O "
                elif (x,y) in self.food:
                    row += "* "
                else:
                    row += ". "

            print(row + "|")
        print("-" *(self.size * 2 + 2))
        '''

        prey_pos = {(o.x, o.y) for o in organisms if o.alive}
        pred_pos = {(p.x, p.y) for p in predators if p.alive}
        print("\n" + "-" *(self.size * 2 + 2))
        for y in range(self.size):
            row = "|"
            for x in range(self.size):
                if (x,y) in pred_pos: row += "X "
                elif (x,y) in prey_pos: row += "O " 
                elif (x,y) in self.food: row += "* "
                else: row += ". "
            print(row + "|")
        print("-" *(self.size * 2 + 2))

    def update(self, population, predators=()):
        self.spawn_food(7)
        pred_locs = [(p.x,p.y) for p in predators if p.alive]
        newborns = []
        for cell in population:
            cell.move(self.size, self.food, pred_locs)
            if (cell.x,cell.y) in self.food:
                self.food.remove((cell.x,cell.y))
                cell.energy += 6
            cell.step()
            child = cell.reproduce()
            if child:
                newborns.append(child)
        return [c for c in population if c.alive] + newborns

    def update_predators(self, predators, prey):
        new_preds = []
        for pred in predators:
            prey_locs = [(p.x, p.y) for p in prey if p.alive]
            pred.move(self.size, prey_locs)
            for p in prey:
                if p.alive and (p.x,p.y) == (pred.x,pred.y):
                    p.alive = False
                    pred.energy += 13
                    break
            pred.step()
            child = pred.reproduce()
            if child:
                new_preds.append(child)

        return [p for p in predators if p.alive] + new_preds


# '''# 1. Graphics

if __name__ == "__main__": #Tells Python: "Only run this simulation block when I execute organisms.py directly." This is a great habit because later we may split our code into multiple files.

    # n_size = int(input("Enter the size of the forest : "))
    # n_prey = int(input("Enter the number of Initial Prey : "))
    # n_pred = int(input("Enter the number of Initial Predators : "))
    # n_food = int(input("Enter the Food per prey : "))

    world = World(size=20,food_count=45)
    prey = [Organism(random.randint(0,19), random.randint(0,19), energy=15) for _ in range(25)]
    predators = [Predator(random.randint(0,19), random.randint(0,19), energy=25) for _ in range(4)]

    for tick in range(1,201):
        prey = world.update(prey, predators)
        predators = world.update_predators(predators,prey)
        prey = [p for p in prey if p.alive]
        if tick % 20 == 0 and prey and predators:
            p_vis = sum(c.dna["vision"] for c in prey) / len(prey)
            x_vis = sum(c.dna["vision"] for c in predators) / len(predators)
            print(f"--- Genes @ Tick {tick} | Prey Vis: {p_vis:.2f} | Pred Vis: {x_vis:.2f} ---")

        world.display(prey, predators)
        print(f"Tick {tick:3d} | Prey (O): {len(prey):2d} | Predators (X): {len(predators)} | Food (*): {len(world.food)}")

        if not prey and not predators:
            print(f"Total extinction at tick {tick}!")
            break

        time.sleep(0.25)


'''
    while population and tick < 501:
        tick += 1
        population = world.update(population)
        world.display(population)
        print(f"Tick: {tick} | Population: {len(population)} | Food: {len(world.food)}")
        time.sleep(0.1)

    print(f"Simulation ended at tick {tick} with {len(population)} organisms")
        
    for tick in range(1,501) :
        population = world.update(population)
        if not population:
            print(f"Extinction at tick {tick}!")
            break
        if tick % 50 == 0:
            avg_speed = sum(c.dna["speed"] for c in population ) / len(population)
            avg_rep = sum(c.dna["repro_energy"] for c in population) / len(population)
            avg_vision = sum(c.dna["vision"] for c in population) / len(population)
            print(f"Tick {tick:3d} | Pop: {len(population):2d} | Avg Speed: {avg_speed:.2f} | Avg Repro: {avg_rep:.2f} | Avg_vis: {avg_vision:.2f}")
    '''

''' #Old code for only 1 organism
    cell = Organism(x=5, y=5 ,energy=5) #Creates an real organisms with our blueprint and energy 5 
    print("A new organisms is born!")

    while cell.alive: #the heartbeat of our organisms
        cell.move(world.size)
        if (cell.x,cell.y) in world.food:
            world.food.remove((cell.x,cell.y))
            cell.energy += 5

        cell.step()     #advances the organisms by one tick


        world.display(cell)
        print(f"Age: {cell.age} | Energy: {cell.energy} | Food left: {len(world.food)} | Alive: {cell.alive}")
        time.sleep(0.5) # Pause for 0.5 sec. Without this, python would run the entire lifesan in a fraction of ms

    print(f"The Organism died at age {cell.age}")
'''
# ''' #Plotting
if __name__ == "__main__":
    world = World(size=20,food_count=80)
    prey = [Organism(random.randint(0,19), random.randint(0,19), energy=15) for _ in range(25)]
    predators = [Predator(random.randint(0,19), random.randint(0,19), energy=25) for _ in range(4)]
    history = {
        "tick": [],
        "prey": [],
        "pred": [],
        "p_vis": [],
        "x_vis": []
    }

    #Collecting the data
    for tick in range(1,25000):
        prey = world.update(prey,predators)
        predators = world.update_predators(predators,prey)
        prey = [p for p in prey if p.alive]

        p_vis = sum(c.dna["vision"] for c in prey) / len(prey) if prey else 0
        x_vis = sum(c.dna["vision"] for c in predators) / len(predators) if predators else 0
    
        history["tick"].append(tick)
        history["prey"].append(len(prey))
        history["pred"].append(len(predators))
        history["p_vis"].append(p_vis)
        history["x_vis"].append(x_vis)

    #Plotting the graph

    fig, (ax1,ax2) = plt.subplots(2,1, figsize = (10,6), sharex=True)

    ax1.plot(history["tick"], history["prey"], label="Prey (O)", color = "green")
    ax1.plot(history["tick"], history["pred"], label="Predators (X)", color = "red")
    ax1.set_xlabel("Tick")
    ax1.set_ylabel("Population")
    ax1.set_title("Ecosystem Population Waves")
    ax1.legend()

    ax2.plot(history["tick"], history["p_vis"], label="Prey Vision", color = "blue")
    ax2.plot(history["tick"], history["x_vis"], label="Predator Vision", color = "orange")
    ax2.set_xlabel("Tick")
    ax2.set_ylabel("Avg Vision")
    ax2.set_title("Sensory Arms Race ( Vision Evolution)")
    ax2.legend()

    plt.tight_layout()
    plt.show()

# '''
