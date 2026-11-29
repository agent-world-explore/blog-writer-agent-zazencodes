# Documentation Index

Welcome to the Autonomous Technical Blog Writer documentation. This index helps you find what you need.

## Quick Navigation

| Document | Purpose | Audience |
|----------|---------|----------|
| [README.md](../README.md) | Project overview, quick start, examples | Everyone |
| [ARCHITECTURE.md](../ARCHITECTURE.md) | System design, data flow, component details | Developers, architects |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | Development setup, testing, PR process | Contributors |
| [CLAUDE.md](../CLAUDE.md) | AI agent development guide, conventions | AI agents, developers |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Local setup, environment config, troubleshooting | New developers |

## By Role

### I want to get started quickly

1. Read [README.md](../README.md) for a project overview
2. Follow setup steps in [DEVELOPMENT.md](DEVELOPMENT.md)
3. Check [CONTRIBUTING.md](../CONTRIBUTING.md) for testing and running the project
4. Review examples in [README.md](../README.md)

### I want to understand how it works

1. Start with [ARCHITECTURE.md](../ARCHITECTURE.md) for system design overview
2. Review data flow and component details in [ARCHITECTURE.md](../ARCHITECTURE.md)
3. Explore the code references in [Key Concepts](#key-concepts) section
4. Check [CLAUDE.md](../CLAUDE.md) for AI agent patterns

### I want to make changes

1. Read [CONTRIBUTING.md](../CONTRIBUTING.md) for development setup
2. Follow the workflow in [CONTRIBUTING.md](../CONTRIBUTING.md)
3. Review code style in [CLAUDE.md](../CLAUDE.md)
4. Run tests as described in [CONTRIBUTING.md](../CONTRIBUTING.md)
5. Create a pull request following the process in [CONTRIBUTING.md](../CONTRIBUTING.md)

### I want to set up an AI agent

1. Read [CLAUDE.md](../CLAUDE.md) for AI agent development guide
2. Review conventions and patterns in [CLAUDE.md](../CLAUDE.md)
3. Check [ARCHITECTURE.md](../ARCHITECTURE.md) for system design context
4. Follow [CONTRIBUTING.md](../CONTRIBUTING.md) for testing your agent

## Troubleshooting

**Setup problems?** → [DEVELOPMENT.md](DEVELOPMENT.md) troubleshooting section

**Code style questions?** → [CLAUDE.md](../CLAUDE.md) code style section

**Workflow issues?** → [ARCHITECTURE.md](../ARCHITECTURE.md) workflow section

**Test failures?** → [CONTRIBUTING.md](../CONTRIBUTING.md) testing section

## Documentation Map

```
blog-writer-agent/
├── README.md                      # Start here
├── CLAUDE.md                      # For AI agents
├── CONTRIBUTING.md                # For contributors
├── ARCHITECTURE.md                # System design details
│
└── docs/
    ├── INDEX.md                   # This file
    ├── DEVELOPMENT.md             # Setup guide
    └── superpowers/
        └── plans/                 # Implementation plans
```

## Key Concepts

**BlogState** - Manages the state of blog posts throughout the generation pipeline. See [state.py](../state.py) for implementation.

**LangGraph** - The graph-based framework orchestrating the blog generation workflow. See [graph.py](../graph.py) for the workflow definition.

**Agents** - AI agents that perform specific tasks in the pipeline. See [agents/](../agents/) folder for available agents.

**Providers** - Integration providers for external services and APIs. See [providers/](../providers/) folder for available providers.

**Configuration** - Project settings and environment configuration. See [config.py](../config.py) for all configurable parameters.

## Contributing to Documentation

Documentation lives in two places:
- Root level: `README.md`, `ARCHITECTURE.md`, `CONTRIBUTING.md`, `CLAUDE.md`
- In docs/: `DEVELOPMENT.md` and this `INDEX.md`

To update documentation:
1. Edit the relevant `.md` file
2. Test that all links point to existing files
3. Commit with a clear message about what changed

When adding new documentation:
1. Place the file in the appropriate location
2. Update this `INDEX.md` to include the new document
3. Add relevant links to other documentation files

## Questions?

Before asking for help, please check:

1. **This index** - Browse the quick navigation and by-role sections above
2. **Relevant documentation file** - Follow the links to get detailed information
3. **Existing issues/discussions** - Check the repository for similar questions

If you can't find the answer:
- Check the troubleshooting section above
- Open an issue on GitHub with details about your problem
- Include relevant error messages and the steps you took
