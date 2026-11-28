# Standards heuristics

The repo's documented rules come first. Skip formatting a tool already enforces. Use these Fowler smells only when the diff shows a concrete maintenance or behavior risk, and report the consequence, not the smell's name.

- **Mysterious Name:** the name hides meaning. Use the domain term.
- **Duplicated Code:** a repeated shape that must change together. Consolidate only if behavior stays correct.
- **Feature Envy:** code reaches into another object's data. Move the behavior to the data.
- **Data Clumps:** values that always travel together. Consider a type.
- **Primitive Obsession:** a raw value loses a domain invariant. Consider a domain type.
- **Repeated Switches:** the same branching on the same concept in several places. Centralize the decision.
- **Shotgun Surgery:** one logical change touches many files. Improve locality.
- **Divergent Change:** one module changes for unrelated reasons. Split responsibilities.
- **Speculative Generality:** flexibility nobody uses. Remove it.
- **Message Chains:** callers navigate `a.b().c().d`. Hide it behind one operation.
- **Middle Man:** a layer that only delegates. Apply the deletion test.
- **Refused Bequest:** a subclass breaks its parent's contract. Reconsider the inheritance.
