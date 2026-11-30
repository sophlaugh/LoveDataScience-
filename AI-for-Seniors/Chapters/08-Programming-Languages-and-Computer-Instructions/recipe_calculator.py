"""Chapter 8: A first recipe calculator. Python 3; standard library only."""
def scale_recipe(servings):
    """Return recorded quantities for a requested positive integer yield."""
    if type(servings) is not int or servings <= 0:
        raise ValueError("Enter a positive whole number of servings.")
    factor = servings / 4
    return (2 * factor, 1 * factor, 2 * factor)

def main():
    servings = 6
    strawberries, blueberries, orange_juice = scale_recipe(servings)
    print(f"Summer fruit salad: {servings} servings")
    print(f"Strawberries: {strawberries:g} cups")
    print(f"Blueberries: {blueberries:g} cups")
    print(f"Orange juice: {orange_juice:g} tablespoons")
    print("Combine, drizzle, toss gently, and chill before serving.")

if __name__ == "__main__":
    main()
