# AI Engineering Rules

## SOLID Application

### S — Single Responsibility
- One reason to change per module
- HTTP, business logic, persistence are separate

### O — Open / Closed
- Extend behavior via composition
- Avoid modifying stable logic

### L — Liskov Substitution
- Interfaces must be safely interchangeable
- No hidden side effects

### I — Interface Segregation
- Small, purpose-built interfaces
- No "god" interfaces

### D — Dependency Inversion
- High-level modules depend on abstractions
- Infrastructure implements interfaces

---

## Backend Rules
- Domain logic must not import FastAPI
- Infrastructure must not leak into domain
- No static service locators
- Explicit dependency wiring

---

## Frontend Rules
- UI components are dumb
- State lives in composables
- API calls isolated in `services/`
- No direct fetch calls in components

---

## Forbidden
- Framework-driven architecture
- Excessive layers
- Abstract base classes without multiple implementations
- Rewriting working code

---

## Output Expectations
- Short, technical explanations
- Concrete code only
- No emojis in code or docs
