---
name: less-go
description: Go, Golang project coding guidelines
references:
  - references/effective_go.md
---

## Golang

### Code 

- Follow "effective go" handbook
- Limit nesting to 3 levels
- Prefer early returns
- Avoid explicit 'else' clause if possible to omit
- Soft limit for a single function or method size is 50 lines; Hard limit is 150 lines
- Wrap errors through fmt.Errorf("%w", err)
- Create new errors as named vars
- Leverage golang's context.Context for request-scoped values, deadlines, and cancellations
- Extensively use interfaces and dependency injection to decouple code better

### Modernization

- Always use "any" instead of interface{}

### Verification

- Build and vet on packages related to current task
- Use golangci-lint on packages related to current task
- Avoid analyzing packages not related to current task

### Project Structure Guidelines:

- api/: gRPC/REST transport definitions and handlers
- cmd/: application entrypoints
- internal/: core application logic (not exposed externally)
- pkg/: shared utilities and packages
- deployments/: deployment configurations
- deployments/config/: application configurations
- build/: dockerfile definitions
- docs/: documentation

### Architecture Patterns:

- Follow "flat" architecture idea: split package into layers of packages:
  - /server/foo/server.go: api server of many handlers
  - /handler/foo/handler.go: handler for on or more API endpoints
  - /domain/foo.go: domain struct for shared use between services
  - /service/foo/service.go: service encapsulating domain logic
  - /model/foo.go: database layer objects
  - /repo/foo/repo.go: repository services implementing database operations over model's objects

- Alternative layout for projects based on ent framework: /model and /repo are replaced by /ent

- Services and repositories must be decoupled by interfaces

