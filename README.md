# Choreography-Based Saga Pattern in Python

A demonstration of the Saga pattern for distributed transactions in microservices architecture, implemented in Python.

## Overview

The Saga pattern manages data consistency across microservices by breaking a transaction into a series of local transactions. Each local transaction updates data within a single service and publishes events to trigger the next step. If any step fails, compensating transactions are executed in reverse order to undo previous changes.

This project demonstrates two approaches:
- **Choreography-based**: Services communicate through events (RabbitMQ)
- **Orchestration-based**: A central orchestrator coordinates the saga steps

## Project Structure

```
├── customer_service.py    # Consumes ORDER_CREATED events, reserves credit
├── order_service.py       # Creates orders and publishes events
├── saga_orchestrator.py   # Orchestrates saga with compensation logic
├── main.py                # Main entry point using choreography pattern
├── pyproject.toml         # Project dependencies
└── README.md
```

## Components

### Order Service (`order_service.py`)
- Creates orders in PENDING state
- Publishes `ORDER_CREATED` events to RabbitMQ

### Customer Service (`customer_service.py`)
- Listens for `ORDER_CREATED` events
- Reserves customer credit
- Publishes `CREDIT_RESERVED` or `CREDIT_FAILED` events

### Saga Orchestrator (`saga_orchestrator.py`)
- Coordinates multi-step transactions with compensation
- Steps: Reserve Stock → Charge Customer → Ship Products
- Automatically rolls back on failure
- Processes 50 orders in parallel using multiprocessing

### Main Application (`main.py`)
- Demonstrates choreography-based saga with event-driven communication
- Runs customer service consumer in background thread
- Creates and processes sample orders

## Prerequisites

- Python 3.8+
- RabbitMQ server running on localhost (for choreography pattern)

## Installation

```bash
# Install dependencies
pip install pika

# Or using pyproject.toml
pip install -e .
```

## Usage

### Run the Saga Orchestrator (No RabbitMQ required)

```bash
python saga_orchestrator.py
```

This processes 50 orders in parallel using multiprocessing across all CPU cores.

### Run the Choreography-Based Demo (Requires RabbitMQ)

```bash
# Start RabbitMQ first, then:
python main.py
```

## Saga Flow

### Orchestration Pattern
```
┌─────────────────────────────────────────────────────────┐
│                    Saga Orchestrator                     │
├─────────────────────────────────────────────────────────┤
│  1. Reserve Stock    ──► Stock Service                  │
│  2. Charge Customer  ──► Payment Service                │
│  3. Ship Products    ──► Shipping Service               │
└─────────────────────────────────────────────────────────┘
         │
         ▼ (on failure)
┌─────────────────────────────────────────────────────────┐
│              Compensating Transactions                   │
├─────────────────────────────────────────────────────────┤
│  3. Cancel Shipping  ◄── Shipping Service               │
│  2. Refund Payment   ◄── Payment Service                │
│  1. Unreserve Stock  ◄── Stock Service                  │
└─────────────────────────────────────────────────────────┘
```

### Choreography Pattern
```
Order Service ──ORDER_CREATED──► Customer Service
                                      │
Customer Service ──CREDIT_RESERVED──► (next service)
                                      │
              ◄──CREDIT_FAILED────── (triggers compensation)
```

## Features

- ✅ Saga pattern with compensating transactions
- ✅ Parallel order processing with multiprocessing
- ✅ Event-driven choreography via RabbitMQ
- ✅ Automatic rollback on failure
- ✅ Configurable worker processes based on CPU cores

## License

MIT