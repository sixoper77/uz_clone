from enum import StrEnum


class VagonType(StrEnum):
    BERTH = "berth"
    COUPE = "coupe"
    DELUXE = "deluxe"
    WOMEN = "women_coupe"


class OrderStatus(StrEnum):
    PENDING = "pending"
    CANCEALED = "cancealed"
    PAID = "paid"
    EXPIRED = "expired"


class TicketStatus(StrEnum):
    PAID = "paid"
    CANCEALED = "cancealed"
    PENDING = "pending"
    EXPIRED = "expired"
