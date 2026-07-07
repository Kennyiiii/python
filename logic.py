def schedule(n, classes, cd):
    """
    Schedule classes into time slots based on constraints.
    
    Args:
        n: number of time slots (1 to n)
        classes: list of class titles
        cd: dictionary of constraints for each class
    
    Returns:
        Dictionary mapping class to time slot, or None if no solution exists
    """
    # Initialize the result dictionary
    result = {}
    # Track which time slots are used
    used_slots = set()
    
    def get_valid_slots(class_name):
        """Get valid time slots for a given class based on constraints."""
        if class_name not in cd:
            # No constraint, any slot from 1 to n is valid
            return set(range(1, n + 1))
        
        constraint = cd[class_name]
        
        if not constraint:
            # Empty constraint means any slot is valid
            return set(range(1, n + 1))
        
        if constraint[0] > 0:
            # Positive numbers: only these slots are allowed
            return set(constraint)
        else:
            # Negative numbers: all slots except these
            forbidden = set(abs(x) for x in constraint)
            return set(range(1, n + 1)) - forbidden
    
    def backtrack(class_idx):
        """Recursively assign time slots to classes."""
        # Base case: all classes have been scheduled
        if class_idx == len(classes):
            return True
        
        current_class = classes[class_idx]
        valid_slots = get_valid_slots(current_class)
        
        # Try each valid slot that hasn't been used
        for slot in valid_slots:
            if slot not in used_slots:
                # Assign this slot to the current class
                result[current_class] = slot
                used_slots.add(slot)
                
                # Recursively try to schedule the remaining classes
                if backtrack(class_idx + 1):
                    return True
                
                # Backtrack if this assignment doesn't lead to a solution
                del result[current_class]
                used_slots.remove(slot)
        
        # No valid slot found for this class
        return False
    
    # Start the backtracking process
    if backtrack(0):
        return result
    else:
        return None


def print_schedule(n, t):
    """
    Print the schedule with one time slot per line.
    
    Args:
        n: number of time slots
        t: dictionary mapping class to time slot
    """
    if t is None:
        print("No valid schedule exists.")
        return
    
    # Create reverse mapping: slot -> class
    slot_to_class = {slot: class_name for class_name, slot in t.items()}
    
    # Print each time slot
    for slot in range(1, n + 1):
        if slot in slot_to_class:
            print(f"{slot:2}: {slot_to_class[slot]}")
        else:
            print(f"{slot:2}: -")

n = 10
classes = ['calculus','logic','python','rust','circuit']
cd = {'calculus':[1,3,5], 'python':[4,6,8,10], 'rust':[-1,-2,-9,-10], 'circuit':[-1,-2,-4,-7,-8]}
t = schedule(n,classes,cd)

if t is not None:
  print_schedule(n,t)