import sys

def main():
    # Validate arguments to ensure we have exactly two numeric parameters
    if len(sys.argv) != 3:
        sys.exit(1)

    try:
        threshold = float(sys.argv[1])
        limit = float(sys.argv[2])
    except ValueError:
        sys.exit(1)

    running_sum = 0.0
    outputs = []

    # Read from stdin, piped input line by line
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            value = float(line)
        except ValueError:
            continue  # Ignore invalid lines (safe assumption)
        
        # We being computation for each value read from stdin based on the conditions set on the Readme
        # 1. Apply threshold
        adjusted = max(0.0, value - threshold)

        # 2. Apply limit constraint
        remaining = limit - running_sum
        if remaining <= 0:
            output = 0.0
        else:
            output = min(adjusted, remaining)

        # Step 3: Update sum
        running_sum += output

        # Store output
        outputs.append(output)

    # Print outputs
    for o in outputs:
        print(f"{o:.1f}")

   
    print(f"{running_sum:.1f}")


if __name__ == "__main__":
    main()
