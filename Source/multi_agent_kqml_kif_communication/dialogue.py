"""Model and execute a KQML/KIF dialogue between procurement and warehouse agents."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


KIF_LANGUAGE: Final[str] = "KIF"
WAREHOUSE_ONTOLOGY: Final[str] = "warehouse-inventory"
TELEVISION_PRODUCT_IDENTIFIER: Final[str] = "television-50-inch"


@dataclass(frozen=True)
class InventoryRecord:
    """Represent the warehouse facts available for one product."""

    product_identifier: str
    available_quantity: int
    hdmi_slot_count: int

    def __post_init__(self) -> None:
        """Validate the product identifier and non-negative inventory values."""
        if not self.product_identifier.strip():
            raise ValueError("product_identifier must be a non-empty string.")
        if self.available_quantity < 0:
            raise ValueError("available_quantity must be zero or greater.")
        if self.hdmi_slot_count < 0:
            raise ValueError("hdmi_slot_count must be zero or greater.")


@dataclass(frozen=True)
class KIFExpression:
    """Represent a predicate and its arguments in KIF-style syntax."""

    predicate: str
    arguments: tuple[str, ...]

    def __post_init__(self) -> None:
        """Validate that the expression contains a predicate and arguments."""
        if not self.predicate.strip():
            raise ValueError("predicate must be a non-empty string.")
        if not self.arguments:
            raise ValueError("arguments must contain at least one value.")
        if any(not argument.strip() for argument in self.arguments):
            raise ValueError("KIF arguments must be non-empty strings.")

    def to_kif(self) -> str:
        """Serialise the expression as a KIF-style proposition."""
        return f"({self.predicate} {' '.join(self.arguments)})"

    def to_dictionary(self) -> dict[str, object]:
        """Return a JSON-compatible representation of the expression."""
        return {
            "predicate": self.predicate,
            "arguments": list(self.arguments),
            "serialised_content": self.to_kif(),
        }


@dataclass(frozen=True)
class KQMLMessage:
    """Represent one KQML message carrying a KIF expression."""

    performative: str
    sender: str
    receiver: str
    content: KIFExpression
    language: str = KIF_LANGUAGE
    ontology: str = WAREHOUSE_ONTOLOGY
    reply_with: str | None = None
    in_reply_to: str | None = None

    def __post_init__(self) -> None:
        """Validate the message envelope and correlation identifiers."""
        required_values = {
            "performative": self.performative,
            "sender": self.sender,
            "receiver": self.receiver,
            "language": self.language,
            "ontology": self.ontology,
        }
        for field_name, field_value in required_values.items():
            if not field_value.strip():
                raise ValueError(f"{field_name} must be a non-empty string.")
        if self.reply_with and self.in_reply_to:
            raise ValueError("A message cannot define both reply_with and in_reply_to.")

    def to_kqml(self) -> str:
        """Serialise the message using a readable KQML envelope."""
        message_lines = [
            f"({self.performative}",
            f"  :sender {self.sender}",
            f"  :receiver {self.receiver}",
        ]
        if self.reply_with:
            message_lines.append(f"  :reply-with {self.reply_with}")
        if self.in_reply_to:
            message_lines.append(f"  :in-reply-to {self.in_reply_to}")
        message_lines.extend(
            [
                f"  :language {self.language}",
                f"  :ontology {self.ontology}",
                f"  :content {self.content.to_kif()})",
            ]
        )
        return "\n".join(message_lines)

    def to_dictionary(self) -> dict[str, object]:
        """Return a JSON-compatible representation of the KQML message."""
        return {
            "performative": self.performative,
            "sender": self.sender,
            "receiver": self.receiver,
            "reply_with": self.reply_with,
            "in_reply_to": self.in_reply_to,
            "language": self.language,
            "ontology": self.ontology,
            "content": self.content.to_dictionary(),
        }


class WarehouseInventory:
    """Provide controlled access to the warehouse product records."""

    def __init__(self, inventory_records: tuple[InventoryRecord, ...]) -> None:
        """Index the supplied inventory records by product identifier."""
        if not inventory_records:
            raise ValueError("inventory_records must contain at least one record.")
        self._records_by_product_identifier = {
            inventory_record.product_identifier: inventory_record
            for inventory_record in inventory_records
        }
        if len(self._records_by_product_identifier) != len(inventory_records):
            raise ValueError("inventory_records must use unique product identifiers.")

    def get_inventory_record(self, product_identifier: str) -> InventoryRecord:
        """Return the inventory record for the requested product."""
        try:
            return self._records_by_product_identifier[product_identifier]
        except KeyError as error:
            raise LookupError(f"Unknown product identifier: {product_identifier}") from error


class ProcurementAgent:
    """Create inventory queries on behalf of the procurement function."""

    def __init__(self, agent_name: str = "Alice") -> None:
        """Initialise the procurement agent with its communication name."""
        if not agent_name.strip():
            raise ValueError("agent_name must be a non-empty string.")
        self.agent_name = agent_name

    def create_available_stock_query(
        self,
        product_identifier: str,
        receiver_name: str,
        query_identifier: str,
    ) -> KQMLMessage:
        """Create an ask-one query for the available product quantity."""
        return self._create_query(
            predicate="available-stock",
            product_identifier=product_identifier,
            requested_value="?quantity",
            receiver_name=receiver_name,
            query_identifier=query_identifier,
        )

    def create_hdmi_slot_query(
        self,
        product_identifier: str,
        receiver_name: str,
        query_identifier: str,
    ) -> KQMLMessage:
        """Create an ask-one query for the product's HDMI-slot count."""
        return self._create_query(
            predicate="hdmi-slot-count",
            product_identifier=product_identifier,
            requested_value="?slot-count",
            receiver_name=receiver_name,
            query_identifier=query_identifier,
        )

    def _create_query(
        self,
        predicate: str,
        product_identifier: str,
        requested_value: str,
        receiver_name: str,
        query_identifier: str,
    ) -> KQMLMessage:
        """Create a correlated KQML query containing a KIF proposition."""
        return KQMLMessage(
            performative="ask-one",
            sender=self.agent_name,
            receiver=receiver_name,
            reply_with=query_identifier,
            content=KIFExpression(
                predicate=predicate,
                arguments=(product_identifier, requested_value),
            ),
        )


class WarehouseAgent:
    """Answer supported warehouse queries from the inventory state."""

    def __init__(
        self,
        warehouse_inventory: WarehouseInventory,
        agent_name: str = "Bob",
    ) -> None:
        """Initialise the warehouse agent and its inventory dependency."""
        if not agent_name.strip():
            raise ValueError("agent_name must be a non-empty string.")
        self.warehouse_inventory = warehouse_inventory
        self.agent_name = agent_name

    def handle_query(self, query_message: KQMLMessage) -> KQMLMessage:
        """Return a tell response or a correlated error for the query."""
        validation_error = self._query_validation_error(query_message)
        if validation_error:
            return self._create_error_response(query_message, validation_error)

        product_identifier = query_message.content.arguments[0]
        try:
            inventory_record = self.warehouse_inventory.get_inventory_record(
                product_identifier
            )
        except LookupError:
            return self._create_error_response(query_message, "unknown-product")

        response_value = self._response_value(
            query_message.content.predicate,
            inventory_record,
        )
        if response_value is None:
            return self._create_error_response(query_message, "unsupported-predicate")

        return KQMLMessage(
            performative="tell",
            sender=self.agent_name,
            receiver=query_message.sender,
            in_reply_to=query_message.reply_with,
            content=KIFExpression(
                predicate=query_message.content.predicate,
                arguments=(product_identifier, response_value),
            ),
        )

    def _query_validation_error(self, query_message: KQMLMessage) -> str:
        """Return the first validation failure found in an incoming query."""
        if query_message.performative != "ask-one":
            return "unsupported-performative"
        if query_message.receiver != self.agent_name:
            return "incorrect-receiver"
        if query_message.language != KIF_LANGUAGE:
            return "unsupported-language"
        if query_message.ontology != WAREHOUSE_ONTOLOGY:
            return "unsupported-ontology"
        if not query_message.reply_with:
            return "missing-reply-identifier"
        if len(query_message.content.arguments) != 2:
            return "invalid-content-arity"
        return ""

    def _response_value(
        self,
        predicate: str,
        inventory_record: InventoryRecord,
    ) -> str | None:
        """Resolve a supported predicate against an inventory record."""
        if predicate == "available-stock":
            return str(inventory_record.available_quantity)
        if predicate == "hdmi-slot-count":
            return str(inventory_record.hdmi_slot_count)
        return None

    def _create_error_response(
        self,
        query_message: KQMLMessage,
        error_reason: str,
    ) -> KQMLMessage:
        """Create a correlated KQML error message for an invalid query."""
        product_identifier = (
            query_message.content.arguments[0]
            if query_message.content.arguments
            else "unknown-product"
        )
        return KQMLMessage(
            performative="error",
            sender=self.agent_name,
            receiver=query_message.sender,
            in_reply_to=query_message.reply_with,
            content=KIFExpression(
                predicate="query-failure",
                arguments=(product_identifier, error_reason),
            ),
        )


def create_warehouse_inventory_dialogue() -> tuple[KQMLMessage, ...]:
    """Execute the two-query dialogue between Alice and Bob."""
    warehouse_inventory = WarehouseInventory(
        inventory_records=(
            InventoryRecord(
                product_identifier=TELEVISION_PRODUCT_IDENTIFIER,
                available_quantity=24,
                hdmi_slot_count=3,
            ),
        )
    )
    alice_procurement_agent = ProcurementAgent(agent_name="Alice")
    bob_warehouse_agent = WarehouseAgent(
        warehouse_inventory=warehouse_inventory,
        agent_name="Bob",
    )

    available_stock_query = alice_procurement_agent.create_available_stock_query(
        product_identifier=TELEVISION_PRODUCT_IDENTIFIER,
        receiver_name=bob_warehouse_agent.agent_name,
        query_identifier="stock-query-001",
    )
    available_stock_response = bob_warehouse_agent.handle_query(
        available_stock_query
    )
    hdmi_slot_query = alice_procurement_agent.create_hdmi_slot_query(
        product_identifier=TELEVISION_PRODUCT_IDENTIFIER,
        receiver_name=bob_warehouse_agent.agent_name,
        query_identifier="hdmi-query-001",
    )
    hdmi_slot_response = bob_warehouse_agent.handle_query(hdmi_slot_query)

    dialogue_messages = (
        available_stock_query,
        available_stock_response,
        hdmi_slot_query,
        hdmi_slot_response,
    )
    validate_dialogue_sequence(dialogue_messages)
    return dialogue_messages


def validate_dialogue_sequence(dialogue_messages: tuple[KQMLMessage, ...]) -> None:
    """Validate order, addressing, semantics and reply correlation."""
    if len(dialogue_messages) != 4:
        raise ValueError("The dialogue must contain exactly four messages.")

    expected_predicates = ("available-stock", "hdmi-slot-count")
    for exchange_index, expected_predicate in enumerate(expected_predicates):
        query_message = dialogue_messages[exchange_index * 2]
        response_message = dialogue_messages[(exchange_index * 2) + 1]
        if query_message.performative != "ask-one":
            raise ValueError("Each exchange must begin with ask-one.")
        if response_message.performative != "tell":
            raise ValueError("Each successful exchange must end with tell.")
        if query_message.sender != response_message.receiver:
            raise ValueError("The response receiver must be the original sender.")
        if query_message.receiver != response_message.sender:
            raise ValueError("The response sender must be the original receiver.")
        if query_message.reply_with != response_message.in_reply_to:
            raise ValueError("Each response must correlate with its query.")
        if query_message.content.predicate != expected_predicate:
            raise ValueError("The query predicate does not match the expected sequence.")
        if response_message.content.predicate != expected_predicate:
            raise ValueError("The response predicate must match the query predicate.")
        if query_message.language != response_message.language:
            raise ValueError("Query and response must use the same content language.")
        if query_message.ontology != response_message.ontology:
            raise ValueError("Query and response must use the same ontology.")
