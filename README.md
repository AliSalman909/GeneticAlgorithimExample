# Warehouse Storage Optimization using Genetic Algorithm

This project gives a demonstration of solving a warehouse storage optimization problem using a **Genetic Algorithm (GA)**. The goal is to assign products to warehouse zones in a way that minimizes storage constraint violations and overall penalty score. 📦⚖️

---

## Problem Overview

A warehouse contains **8 storage zones**, each with different characteristics and weight capacities. There are **20 products**, and each product has properties such as:

- weight ⚖️
- category 🏷️
- fragile status 🥛
- hazardous status ☣️
- temperature-control requirement ❄️
- demand level 🚚

The task is to find the best storage plan while satisfying operational constraints as much as possible. The objective is to **minimize the total penalty score**, where a lower score represents a better solution. 🎯📉

---

## Genetic Algorithm Approach 

This project uses the following Genetic Algorithm components:

- **Chromosome Representation** → a list of 20 genes, where each gene stores the assigned zone for one product
- **Initial Population** → randomly generated valid chromosomes 
- **Selection Strategy** → Tournament Selection 
- **Crossover Method** → Two-Point Crossover 
- **Mutation Method** → Per-gene random zone reassignment with configurable mutation probability 
- **Termination Condition** → stop when maximum generations are reached or fitness becomes 0

---

## Fitness Function 

The fitness function calculates the total penalty of a storage plan.  
A lower fitness score is better.  
A score of **0** means all constraints are satisfied. 

The following penalties are included:

- Zone capacity exceeded → `+2 per excess kg` 
- Fragile item outside Z3 → `+8 per product` 
- Hazardous item outside Z5 → `+10 per product` 
- Temperature-controlled item outside Z4 or Z8 → `+9 per product` 
- High-demand item not placed in Z6 → `+5 per product` 
- Heavy item greater than 40 kg not in Z1 → `+4 per product` 
- Same-category products in different zones → `+3 per pair` 
- Food and chemical products in the same zone → `+15 per pair` 
- Non-eligible product placed in Z8 → `+12 per product` 

---

## Constraints Handled 

This implementation handles all required constraints from the assignment:

1. Zone weight capacity 
2. Fragile product protection 
3. Hazardous material isolation 
4. Temperature-controlled storage 
5. Fast-moving product accessibility 
6. Heavy item placement 
7. Product compatibility by category 
8. Food and chemical incompatibility 
9. Loading dock restriction for Z8 

---

## Project Structure 

- `assignment2.py` → main Python implementation of the Genetic Algorithm 
- `warehouse_plan.xlsx` → exported Excel output containing optimized storage results and summaries 

---

## How It Works 

1. A random population of warehouse storage plans is generated
2. Each plan is evaluated using the fitness function 
3. Tournament Selection chooses better parents 
4. Two-Point Crossover combines parents to create offspring 
5. Mutation randomly changes some genes to maintain diversity 
6. The process repeats for multiple generations until termination 
7. The best storage plan is printed and optionally exported to Excel 

---

## Output 

The program displays:

- Best storage plan by zone 
- Best fitness score achieved 
- Number of generations run 
- Remaining constraint violations, if any 

It also exports the optimized result to an Excel file for better visualization. 

---

## Example Features of the Implementation 

- Configurable population size 
- Configurable generation count 
- Configurable mutation rate 
- Elitism support to preserve best chromosomes 
- Detailed violation reporting 
- Excel export bonus implementation 

---

## Technologies Used 

- **Python 3** 
- **openpyxl** for Excel export 

---

## How to Run 

### 1. Clone the repository
```bash
git clone https://github.com/your-username/your-repository-name.git
cd your-repository-name
