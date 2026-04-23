import random
from collections import defaultdict
from itertools import combinations


# (name, weight_kg, category, fragile, hazardous, temp_ctrl, high_demand)
PRODUCTS = [
    ("Glass Bottles",      20, "Beverage",    True,  False, False, False),  # P1
    ("Frozen Meat",        30, "Food",        False, False, True,  True ),  # P2
    ("Cleaning Acid",      10, "Chemical",    False, True,  False, False),  # P3
    ("Rice Bags",          50, "Grocery",     False, False, False, True ),  # P4
    ("Ceramic Plates",     15, "Kitchenware", True,  False, False, False),  # P5
    ("Ice Cream",          25, "Food",        False, False, True,  True ),  # P6
    ("Detergent",          12, "Chemical",    False, True,  False, False),  # P7
    ("Chips Carton",        8, "Snacks",      False, False, False, True ),  # P8
    ("Olive Oil Bottles",  18, "Grocery",     True,  False, False, False),  # P9
    ("Industrial Bleach",  22, "Chemical",    False, True,  False, False),  # P10
    ("Yogurt Cartons",     14, "Food",        False, False, True,  True ),  # P11
    ("Flour Bags",         45, "Grocery",     False, False, False, True ),  # P12
    ("Wine Bottles",       16, "Beverage",    True,  False, False, False),  # P13
    ("Paint Cans",         28, "Chemical",    False, True,  False, False),  # P14
    ("Biscuit Boxes",       6, "Snacks",      False, False, False, True ),  # P15
    ("Motor Oil",          35, "Chemical",    False, True,  False, False),  # P16
    ("Frozen Fish",        20, "Food",        False, False, True,  True ),  # P17
    ("Bubble Wrap Rolls",  10, "Packaging",   True,  False, False, False),  # P18
    ("Wheat Sacks",        40, "Grocery",     False, False, False, True ),  # P19
    ("Hand Sanitizer",      8, "Chemical",    True,  False, False, False),  # P20
]

N_PRODUCTS = len(PRODUCTS)   # 20
N_ZONES    = 8               # Z1 … Z8

# Zone capacities in kg  (index 0 = Z1, …, 7 = Z8)
ZONE_CAPACITY = [120, 80, 80, 80, 80, 60, 150, 100]

# Zone index constants (0-based)
Z1, Z2, Z3, Z4, Z5, Z6, Z7, Z8 = range(8)

ZONE_NAMES = [
    "Z1 – Heavy Item Floor Storage",
    "Z2 – Standard Rack Storage",
    "Z3 – Fragile Item Shelf",
    "Z4 – Temperature Controlled Storage",
    "Z5 – Hazardous Material Storage",
    "Z6 – Fast-Moving Product Area (Near Exit)",
    "Z7 – Bulk Dry Storage",
    "Z8 – Refrigerated Loading Dock",
]

FRAGILE_IDX     = [i for i, p in enumerate(PRODUCTS) if p[3]]
HAZARDOUS_IDX   = [i for i, p in enumerate(PRODUCTS) if p[4]]
TEMP_IDX        = [i for i, p in enumerate(PRODUCTS) if p[5]]
HIGH_DEMAND_IDX = [i for i, p in enumerate(PRODUCTS) if p[6]]
HEAVY_IDX       = [i for i, p in enumerate(PRODUCTS) if p[1] > 40]   # P4, P12

# Z8 eligible = temp-controlled AND high-demand (Ice Cream included per TA)
Z8_ELIGIBLE = set(TEMP_IDX) & set(HIGH_DEMAND_IDX)

FOOD_IDX     = {i for i, p in enumerate(PRODUCTS) if p[2] == "Food"}
CHEMICAL_IDX = {i for i, p in enumerate(PRODUCTS) if p[2] == "Chemical"}

_cat_groups: dict = defaultdict(list)
for _i, _p in enumerate(PRODUCTS):
    _cat_groups[_p[2]].append(_i)
CATEGORY_PAIRS = [
    (a, b) for grp in _cat_groups.values() for a, b in combinations(grp, 2)
]


def fitness(chromosome: list[int]) -> float:  #fitness function, returns penalty for each chromosone
    
    penalty = 0.0

    #  Zone weight capacities 
    zone_wt = [0.0] * N_ZONES
    for i, z in enumerate(chromosome):
        zone_wt[z] += PRODUCTS[i][1]
    for z in range(N_ZONES):
        excess = zone_wt[z] - ZONE_CAPACITY[z]
        if excess > 0:
            penalty += excess * 2

    #  Fragile must be in Z3
    for i in FRAGILE_IDX:
        if chromosome[i] != Z3:
            penalty += 8

    # Hazardous must be in Z5 
    for i in HAZARDOUS_IDX:
        if chromosome[i] != Z5:
            penalty += 10

    # Temperature-controlled must be in Z4 or Z8 
    for i in TEMP_IDX:
        if chromosome[i] not in (Z4, Z8):
            penalty += 9

    #High-demand should be in Z6 
    for i in HIGH_DEMAND_IDX:
        if chromosome[i] != Z6:
            penalty += 5

    # Heavy (>40 kg) must be in Z1 
    for i in HEAVY_IDX:
        if chromosome[i] != Z1:
            penalty += 4

    #  Category compatibility
    for a, b in CATEGORY_PAIRS:
        if chromosome[a] != chromosome[b]:
            penalty += 3

    # Food-Chemical zone sharing 
    zone_food = defaultdict(int)
    zone_chem = defaultdict(int)
    for i, z in enumerate(chromosome):
        if i in FOOD_IDX:     zone_food[z] += 1
        if i in CHEMICAL_IDX: zone_chem[z] += 1
    for z in range(N_ZONES):
        penalty += zone_food[z] * zone_chem[z] * 15

    # Non-eligible products in Z8
    for i, z in enumerate(chromosome):
        if z == Z8 and i not in Z8_ELIGIBLE:
            penalty += 12

    return penalty

# Genetic Algo: 

def random_chromosome() -> list[int]:
    return [random.randint(0, N_ZONES - 1) for _ in range(N_PRODUCTS)]


def create_population(size: int) -> list[list[int]]:
    return [random_chromosome() for _ in range(size)]


def tournament_selection( #pick top k and do tournament selection
    population: list[list[int]],
    fitnesses:  list[float],
    k: int = 5,
) -> list[int]:
    
    indices   = random.sample(range(len(population)), k)
    winner_idx = min(indices, key=lambda i: fitnesses[i])
    return list(population[winner_idx])


def two_point_crossover(
    p1: list[int], p2: list[int]
) -> tuple[list[int], list[int]]:
    
    a, b = sorted(random.sample(range(N_PRODUCTS), 2))
    c1 = p1[:a] + p2[a:b] + p1[b:]
    c2 = p2[:a] + p1[a:b] + p2[b:]
    return c1, c2


def mutate(chromosome: list[int], rate: float = 0.05) -> list[int]:
    
    return [
        random.randint(0, N_ZONES - 1) if random.random() < rate else g
        for g in chromosome
    ]


# MAIN GENETIC ALGORITHM LOOP

def run_ga(
    pop_size:      int   = 150,
    n_gen:         int   = 300,
    mutation_rate: float = 0.05,
    tournament_k:  int   = 5,
    elite_count:   int   = 2,
) -> tuple[list[int], float, int]:
    
    # Initialise
    population = create_population(pop_size)
    fitnesses  = [fitness(c) for c in population]

    best_idx  = min(range(pop_size), key=lambda i: fitnesses[i])
    best_chr  = list(population[best_idx])
    best_fit  = fitnesses[best_idx]
    best_gen  = 0

    print(f"\n{'Gen':>6}  {'Global Best':>12}  {'Gen Best':>10}")
    print("─" * 36)

    for gen in range(n_gen):
        # Termination: optimal found
        if best_fit == 0:
            print(f"\n  ✓ Perfect solution (fitness = 0) at generation {gen}!")
            break

        # Elitism: carry forward the best individuals unchanged 
        order    = sorted(range(pop_size), key=lambda i: fitnesses[i])
        new_pop  = [list(population[order[e]]) for e in range(elite_count)]

        #  Fill rest via selection- crossover- mutation 
        while len(new_pop) < pop_size:
            p1 = tournament_selection(population, fitnesses, k=tournament_k)
            p2 = tournament_selection(population, fitnesses, k=tournament_k)
            c1, c2 = two_point_crossover(p1, p2)
            new_pop.append(mutate(c1, mutation_rate))
            if len(new_pop) < pop_size:
                new_pop.append(mutate(c2, mutation_rate))

        # Evaluate new generation 
        population = new_pop[:pop_size]
        fitnesses  = [fitness(c) for c in population]

        gen_best_idx = min(range(pop_size), key=lambda i: fitnesses[i])
        gen_best_fit = fitnesses[gen_best_idx]

        if gen_best_fit < best_fit:
            best_fit  = gen_best_fit
            best_chr  = list(population[gen_best_idx])
            best_gen  = gen + 1

        # Progress report every generation
        print(f"{gen+1:>6}  {best_fit:>12.1f}  {gen_best_fit:>10.1f}")

    print(f"\n  Final best fitness: {best_fit}  (found at generation {best_gen})")
    return best_chr, best_fit, best_gen


# REPORTING

def get_violations(chromosome: list[int]) -> list[str]:
    violations = []

    zone_wt = [0.0] * N_ZONES
    for i, z in enumerate(chromosome):
        zone_wt[z] += PRODUCTS[i][1]
    for z in range(N_ZONES):
        excess = zone_wt[z] - ZONE_CAPACITY[z]
        if excess > 0:
            p = int(excess * 2)
            violations.append(
                f"[Weight] Z{z+1} over by {excess:.0f} kg → penalty +{p}"
            )

    for i in FRAGILE_IDX:
        if chromosome[i] != Z3:
            violations.append(
                f"[Fragile] {PRODUCTS[i][0]} in Z{chromosome[i]+1} (should be Z3) → +8"
            )
    for i in HAZARDOUS_IDX:
        if chromosome[i] != Z5:
            violations.append(
                f"[Hazardous] {PRODUCTS[i][0]} in Z{chromosome[i]+1} (should be Z5) → +10"
            )
    for i in TEMP_IDX:
        if chromosome[i] not in (Z4, Z8):
            violations.append(
                f"[Temp-Ctrl] {PRODUCTS[i][0]} in Z{chromosome[i]+1} (should be Z4/Z8) → +9"
            )
    for i in HIGH_DEMAND_IDX:
        if chromosome[i] != Z6:
            violations.append(
                f"[High-Demand] {PRODUCTS[i][0]} in Z{chromosome[i]+1} (should be Z6) → +5"
            )
    for i in HEAVY_IDX:
        if chromosome[i] != Z1:
            violations.append(
                f"[Heavy] {PRODUCTS[i][0]} in Z{chromosome[i]+1} (should be Z1) → +4"
            )

    for a, b in CATEGORY_PAIRS:
        if chromosome[a] != chromosome[b]:
            violations.append(
                f"[Compat] {PRODUCTS[a][0]} (Z{chromosome[a]+1}) ≠ "
                f"{PRODUCTS[b][0]} (Z{chromosome[b]+1}) "
                f"[{PRODUCTS[a][2]}] → +3"
            )

    zone_food: dict = defaultdict(list)
    zone_chem: dict = defaultdict(list)
    for i, z in enumerate(chromosome):
        if i in FOOD_IDX:     zone_food[z].append(PRODUCTS[i][0])
        if i in CHEMICAL_IDX: zone_chem[z].append(PRODUCTS[i][0])
    for z in range(N_ZONES):
        for f in zone_food[z]:
            for c in zone_chem[z]:
                violations.append(
                    f"[Food-Chem] Z{z+1}: {f} & {c} → +15"
                )

    for i, z in enumerate(chromosome):
        if z == Z8 and i not in Z8_ELIGIBLE:
            violations.append(
                f"[Z8-Restrict] {PRODUCTS[i][0]} not eligible for Z8 → +12"
            )

    return violations


def print_storage_plan(chromosome: list[int], best_fit: float,
                       total_gen: int, best_gen: int) -> None:
    zone_prods:  dict = defaultdict(list)
    zone_wt:     list = [0.0] * N_ZONES
    for i, z in enumerate(chromosome):
        zone_prods[z].append(PRODUCTS[i][0])
        zone_wt[z] += PRODUCTS[i][1]

    sep = "═" * 70
    print(f"\n{sep}")
    print("       OPTIMAL WAREHOUSE STORAGE PLAN")
    print(sep)
    for z in range(N_ZONES):
        items  = ", ".join(zone_prods[z]) if zone_prods[z] else "(empty)"
        cap    = ZONE_CAPACITY[z]
        wt     = zone_wt[z]
        flag   = "  ⚠ OVER" if wt > cap else ""
        print(f"  {ZONE_NAMES[z]}  [{wt:.0f}/{cap} kg{flag}]")
        print(f"    ▶ {items}")
    print(sep)
    print(f"  Best Fitness Score : {best_fit}")
    print(f"  Total Generations  : {total_gen}")
    print(f"  Best Found at Gen  : {best_gen}")
    print(sep)

    violations = get_violations(chromosome)
    if not violations:
        print("  ✓ No constraint violations – optimal solution achieved!")
    else:
        print(f"  Remaining Violations ({len(violations)}):")
        for v in violations:
            print(f"    • {v}")
    print(sep)

#bonus , export to excel
def export_to_excel(chromosome: list[int], best_fit: float,
                    filename: str = "warehouse_plan.xlsx") -> None:
    
    try:
        import openpyxl
        from openpyxl.styles import (
            PatternFill, Font, Alignment, Border, Side
        )
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("\n  [Bonus] openpyxl not found. Install with:  pip install openpyxl")
        return

    # Colour palette – one colour per zone
    ZONE_COLOURS = [
        "FFC7CE",  # Z1 – red tint
        "FFEB9C",  # Z2 – yellow
        "C6EFCE",  # Z3 – green
        "BDD7EE",  # Z4 – blue
        "F4B8A0",  # Z5 – orange
        "E2EFDA",  # Z6 – light green
        "D9D9D9",  # Z7 – grey
        "DDEBF7",  # Z8 – light blue
    ]

    thin = Side(style="thin")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    wb = openpyxl.Workbook()

    #  Sheet 1: Product Assignments 
    ws1 = wb.active
    ws1.title = "Product Assignments"

    headers = [
        "Product", "Weight (kg)", "Category", "Fragile",
        "Hazardous", "Temp-Ctrl", "High-Demand",
        "Assigned Zone", "Zone Name",
    ]
    for col, h in enumerate(headers, 1):
        cell = ws1.cell(row=1, column=col, value=h)
        cell.font      = Font(bold=True, color="FFFFFF")
        cell.fill      = PatternFill("solid", fgColor="2E4057")
        cell.alignment = Alignment(horizontal="center")
        cell.border    = border

    bool_str = {True: "Yes", False: "No"}
    for row_i, (i, p) in enumerate(zip(chromosome, PRODUCTS), 2):
        z     = chromosome[PRODUCTS.index(p)]   # zone index
        z_col = ZONE_COLOURS[z]
        fill  = PatternFill("solid", fgColor=z_col)

        values = [
            p[0],                     # name
            p[1],                     # weight
            p[2],                     # category
            bool_str[p[3]],           # fragile
            bool_str[p[4]],           # hazardous
            bool_str[p[5]],           # temp ctrl
            bool_str[p[6]],           # high demand
            f"Z{z+1}",                # zone code
            ZONE_NAMES[z],            # zone description
        ]
        for col, val in enumerate(values, 1):
            cell = ws1.cell(row=row_i, column=col, value=val)
            cell.fill      = fill
            cell.alignment = Alignment(horizontal="center")
            cell.border    = border

    # Column widths
    col_widths = [22, 12, 14, 10, 12, 12, 13, 14, 38]
    for col, w in enumerate(col_widths, 1):
        ws1.column_dimensions[get_column_letter(col)].width = w

    # ── Sheet 2: Zone Summary 
    ws2 = wb.create_sheet("Zone Summary")

    zone_prods = defaultdict(list)
    zone_wt    = [0.0] * N_ZONES
    for idx, z in enumerate(chromosome):
        zone_prods[z].append(PRODUCTS[idx][0])
        zone_wt[z] += PRODUCTS[idx][1]

    h2 = ["Zone", "Description", "Capacity (kg)", "Load (kg)",
          "Utilisation (%)", "Status", "Products"]
    for col, h in enumerate(h2, 1):
        cell = ws2.cell(row=1, column=col, value=h)
        cell.font      = Font(bold=True, color="FFFFFF")
        cell.fill      = PatternFill("solid", fgColor="2E4057")
        cell.alignment = Alignment(horizontal="center")
        cell.border    = border

    for z in range(N_ZONES):
        cap    = ZONE_CAPACITY[z]
        load   = zone_wt[z]
        util   = round(load / cap * 100, 1)
        status = "⚠ OVER" if load > cap else "OK"
        prods  = ", ".join(zone_prods[z]) if zone_prods[z] else "–"
        fill   = PatternFill("solid", fgColor=ZONE_COLOURS[z])

        row_vals = [
            f"Z{z+1}",
            ZONE_NAMES[z].split("–")[1].strip(),
            cap, load, util, status, prods,
        ]
        for col, val in enumerate(row_vals, 1):
            cell = ws2.cell(row=z + 2, column=col, value=val)
            cell.fill      = fill
            cell.alignment = Alignment(horizontal="center", wrap_text=True)
            cell.border    = border

    ws2.column_dimensions["A"].width = 6
    ws2.column_dimensions["B"].width = 30
    ws2.column_dimensions["C"].width = 14
    ws2.column_dimensions["D"].width = 12
    ws2.column_dimensions["E"].width = 16
    ws2.column_dimensions["F"].width = 10
    ws2.column_dimensions["G"].width = 55

    # ── Sheet 3: Fitness Summary 
    ws3 = wb.create_sheet("Fitness Summary")
    violations = get_violations(chromosome)
    ws3["A1"] = "Metric"
    ws3["B1"] = "Value"
    for cell in [ws3["A1"], ws3["B1"]]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="2E4057")

    ws3["A2"] = "Best Fitness Score"
    ws3["B2"] = best_fit
    ws3["A3"] = "Number of Violations"
    ws3["B3"] = len(violations)

    ws3["A5"] = "Violation Details"
    ws3["A5"].font = Font(bold=True)
    for row_i, v in enumerate(violations, 6):
        ws3.cell(row=row_i, column=1, value=v)
    ws3.column_dimensions["A"].width = 80

    wb.save(filename)
    print(f"\n  [Bonus] Excel report saved → {filename}")



if __name__ == "__main__":
    random.seed(42)   # reproducibility

    # ── Configurable parameters 
    POP_SIZE      = 250   # population size 
    N_GEN         = 900  # max generations 
    MUTATION_RATE = 0.05  # per-gene mutation probability
    TOURNAMENT_K  = 5     # tournament selection size
    ELITE_COUNT   = 2     # number of elites carried each generation

    sep = "═" * 70
    print(sep)
    print("  Warehouse Storage Optimisation – Genetic Algorithm")
    print(sep)
    print(f"  Population Size  : {POP_SIZE}")
    print(f"  Max Generations  : {N_GEN}")
    print(f"  Mutation Rate    : {MUTATION_RATE}")
    print(f"  Tournament Size  : {TOURNAMENT_K}")
    print(f"  Elite Preserved  : {ELITE_COUNT}")
    print(sep)

    best_chr, best_fit, best_gen = run_ga(
        pop_size      = POP_SIZE,
        n_gen         = N_GEN,
        mutation_rate = MUTATION_RATE,
        tournament_k  = TOURNAMENT_K,
        elite_count   = ELITE_COUNT,
    )

    print_storage_plan(best_chr, best_fit, N_GEN, best_gen)

    # Bonus: export to Excel (comment out if openpyxl not available)
    export_to_excel(best_chr, best_fit, "warehouse_plan.xlsx")
