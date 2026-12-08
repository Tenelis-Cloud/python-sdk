"""Typed API results, generated from the OpenAPI spec by ``scripts/generate_models.py``. Do not edit.

Every class is a ``dict`` with typed properties: ``info.sandbox_id`` and ``info["sandbox_id"]``
both work, and fields added to the API later stay available through the mapping interface.
"""

# fmt: off
# ruff: noqa: E501
from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._model import Model, add_routes, register


@register
class ActiveTunnelView(Model):
    _fields = {'bytes_in': ('bytes_in', None, False), 'bytes_out': ('bytes_out', None, False), 'created_at': ('created_at', None, False), 'duration_ms': ('duration_ms', None, False), 'id': ('id', None, False), 'port': ('port', None, False), 'remote_addr': ('remote_addr', None, False), 'sandbox_id': ('sandbox_id', None, False), 'target_host': ('target_host', None, False)}

    @property
    def bytes_in(self) -> Optional[int]:
        return self._get('bytes_in', None, False)

    @property
    def bytes_out(self) -> Optional[int]:
        return self._get('bytes_out', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def duration_ms(self) -> Optional[int]:
        return self._get('duration_ms', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def port(self) -> Optional[int]:
        return self._get('port', None, False)

    @property
    def remote_addr(self) -> Optional[str]:
        return self._get('remote_addr', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def target_host(self) -> Optional[str]:
        return self._get('target_host', None, False)



@register
class AgentMessage(Model):
    _fields = {'author': ('author', None, False), 'content': ('content', None, False), 'created_at': ('created_at', None, False), 'id': ('id', None, False), 'kind': ('kind', None, False), 'model': ('model', None, False), 'role': ('role', None, False)}

    @property
    def author(self) -> Optional[str]:
        return self._get('author', None, False)

    @property
    def content(self) -> Optional[str]:
        return self._get('content', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def kind(self) -> Optional[str]:
        """"" | steer | constraint"""
        return self._get('kind', None, False)

    @property
    def model(self) -> Optional[str]:
        return self._get('model', None, False)

    @property
    def role(self) -> Optional[str]:
        """user | assistant | system | tool"""
        return self._get('role', None, False)



@register
class AgentResponse(Model):
    _fields = {'id': ('id', None, False), 'stream_id': ('stream_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'session_id': ('session_id', None, False), 'output_text': ('output_text', None, False), 'status': ('status', None, False)}

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def stream_id(self) -> Optional[str]:
        """Replay the events with GET /v1/sandboxes/{id}/agent/streams/{stream_id}."""
        return self._get('stream_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)

    @property
    def output_text(self) -> Optional[str]:
        return self._get('output_text', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)



@register
class AgentSession(Model):
    _fields = {'channel': ('channel', None, False), 'created_at': ('created_at', None, False), 'external_chat_id': ('external_chat_id', None, False), 'id': ('id', None, False), 'messages': ('messages', 'AgentMessage', True), 'model': ('model', None, False), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'title': ('title', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def channel(self) -> Optional[str]:
        """api | telegram | slack | discord | whatsapp"""
        return self._get('channel', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def external_chat_id(self) -> Optional[str]:
        return self._get('external_chat_id', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def messages(self) -> Optional[List["AgentMessage"]]:
        return self._get('messages', "AgentMessage", True)

    @property
    def model(self) -> Optional[str]:
        return self._get('model', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class AgentSessionEvent(Model):
    """Data of one shared-session event; the SSE `event` field names it. `session.turn.started`: stream_id, session_id, sandbox_id, model, input. `session.output.delta`: stream_id, session_id, delta. `session.turn.completed`: stream_id, session_id, message_id, output_text, steering_applied. `session.presen"""
    _fields = {'stream_id': ('stream_id', None, False), 'session_id': ('session_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'model': ('model', None, False), 'input': ('input', None, False), 'delta': ('delta', None, False), 'message_id': ('message_id', None, False), 'output_text': ('output_text', None, False), 'steering_applied': ('steering_applied', None, False), 'action': ('action', None, False), 'participant': ('participant', None, False), 'participants': ('participants', None, False), 'active_count': ('active_count', None, False), 'steering': ('steering', None, False), 'in_flight': ('in_flight', None, False), 'applied': ('applied', None, False), 'count': ('count', None, False)}

    @property
    def stream_id(self) -> Optional[str]:
        return self._get('stream_id', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def model(self) -> Optional[str]:
        return self._get('model', None, False)

    @property
    def input(self) -> Optional[str]:
        return self._get('input', None, False)

    @property
    def delta(self) -> Optional[str]:
        return self._get('delta', None, False)

    @property
    def message_id(self) -> Optional[str]:
        return self._get('message_id', None, False)

    @property
    def output_text(self) -> Optional[str]:
        return self._get('output_text', None, False)

    @property
    def steering_applied(self) -> Optional[int]:
        return self._get('steering_applied', None, False)

    @property
    def action(self) -> Optional[str]:
        return self._get('action', None, False)

    @property
    def participant(self) -> Optional[Dict[str, Any]]:
        return self._get('participant', None, False)

    @property
    def participants(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('participants', None, False)

    @property
    def active_count(self) -> Optional[int]:
        return self._get('active_count', None, False)

    @property
    def steering(self) -> Optional[Dict[str, Any]]:
        """The steering message (id, session_id, author, message, mode, ...)."""
        return self._get('steering', None, False)

    @property
    def in_flight(self) -> Optional[bool]:
        """Whether a turn was running when the message was queued."""
        return self._get('in_flight', None, False)

    @property
    def applied(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('applied', None, False)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)



@register
class AgentStreamEvent(Model):
    """Data of one agent response event; the SSE `event` field names it and `id` is the sequence number to resume from (`Last-Event-ID`). `response.created`: stream_id, session_id, sandbox_id, model. `response.output_text.delta`: delta. `response.completed`: session_id, message_id, output_text, steering_ap"""
    _fields = {'stream_id': ('stream_id', None, False), 'session_id': ('session_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'model': ('model', None, False), 'delta': ('delta', None, False), 'message_id': ('message_id', None, False), 'output_text': ('output_text', None, False), 'steering_applied': ('steering_applied', None, False)}

    @property
    def stream_id(self) -> Optional[str]:
        return self._get('stream_id', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def model(self) -> Optional[str]:
        return self._get('model', None, False)

    @property
    def delta(self) -> Optional[str]:
        """Text added to the answer."""
        return self._get('delta', None, False)

    @property
    def message_id(self) -> Optional[str]:
        return self._get('message_id', None, False)

    @property
    def output_text(self) -> Optional[str]:
        """The whole answer (`response.completed`)."""
        return self._get('output_text', None, False)

    @property
    def steering_applied(self) -> Optional[int]:
        """Steering messages applied during the turn."""
        return self._get('steering_applied', None, False)



@register
class AsyncTask(Model):
    _fields = {'args': ('args', None, False), 'attempts': ('attempts', None, False), 'callback_delivered': ('callback_delivered', None, False), 'callback_error': ('callback_error', None, False), 'callback_status': ('callback_status', None, False), 'callback_url': ('callback_url', None, False), 'completed_at': ('completed_at', None, False), 'created_at': ('created_at', None, False), 'duration_ms': ('duration_ms', None, False), 'error': ('error', None, False), 'id': ('id', None, False), 'kwargs': ('kwargs', None, False), 'max_retries': ('max_retries', None, False), 'payload': ('payload', None, False), 'project_id': ('project_id', None, False), 'queue_id': ('queue_id', None, False), 'queue_slug': ('queue_slug', None, False), 'result': ('result', None, False), 'started_at': ('started_at', None, False), 'status': ('status', None, False), 'stderr': ('stderr', None, False), 'stdout': ('stdout', None, False), 'worker_sandbox_id': ('worker_sandbox_id', None, False)}

    @property
    def args(self) -> Optional[List[Any]]:
        return self._get('args', None, False)

    @property
    def attempts(self) -> Optional[int]:
        return self._get('attempts', None, False)

    @property
    def callback_delivered(self) -> Optional[bool]:
        return self._get('callback_delivered', None, False)

    @property
    def callback_error(self) -> Optional[str]:
        return self._get('callback_error', None, False)

    @property
    def callback_status(self) -> Optional[int]:
        return self._get('callback_status', None, False)

    @property
    def callback_url(self) -> Optional[str]:
        return self._get('callback_url', None, False)

    @property
    def completed_at(self) -> Optional[str]:
        return self._get('completed_at', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def duration_ms(self) -> Optional[int]:
        return self._get('duration_ms', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def kwargs(self) -> Optional[Dict[str, Any]]:
        return self._get('kwargs', None, False)

    @property
    def max_retries(self) -> Optional[int]:
        return self._get('max_retries', None, False)

    @property
    def payload(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('payload', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def queue_id(self) -> Optional[str]:
        return self._get('queue_id', None, False)

    @property
    def queue_slug(self) -> Optional[str]:
        return self._get('queue_slug', None, False)

    @property
    def result(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('result', None, False)

    @property
    def started_at(self) -> Optional[str]:
        return self._get('started_at', None, False)

    @property
    def status(self) -> Optional[str]:
        """queued | running | completed | failed | dead_letter | cancelled"""
        return self._get('status', None, False)

    @property
    def stderr(self) -> Optional[str]:
        return self._get('stderr', None, False)

    @property
    def stdout(self) -> Optional[str]:
        return self._get('stdout', None, False)

    @property
    def worker_sandbox_id(self) -> Optional[str]:
        return self._get('worker_sandbox_id', None, False)



@register
class AuthPrincipal(Model):
    _fields = {'key_id': ('key_id', None, False), 'name': ('name', None, False), 'principal_type': ('principal_type', None, False), 'project_id': ('project_id', None, False), 'role': ('role', None, False), 'scopes': ('scopes', None, False), 'suspended': ('suspended', None, False)}

    @property
    def key_id(self) -> Optional[str]:
        return self._get('key_id', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def principal_type(self) -> Optional[str]:
        return self._get('principal_type', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def role(self) -> Optional[str]:
        return self._get('role', None, False)

    @property
    def scopes(self) -> Optional[List[str]]:
        return self._get('scopes', None, False)

    @property
    def suspended(self) -> Optional[bool]:
        return self._get('suspended', None, False)



@register
class BatchItem(Model):
    _fields = {'attempts': ('attempts', None, False), 'duration_ms': ('duration_ms', None, False), 'error': ('error', None, False), 'index': ('index', None, False), 'result': ('result', None, False), 'status': ('status', None, False)}

    @property
    def attempts(self) -> Optional[int]:
        return self._get('attempts', None, False)

    @property
    def duration_ms(self) -> Optional[int]:
        return self._get('duration_ms', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)

    @property
    def index(self) -> Optional[int]:
        return self._get('index', None, False)

    @property
    def result(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('result', None, False)

    @property
    def status(self) -> Optional[str]:
        """queued | running | succeeded | failed"""
        return self._get('status', None, False)



@register
class BatchJob(Model):
    _fields = {'code': ('code', None, False), 'command': ('command', None, False), 'completed': ('completed', None, False), 'concurrency': ('concurrency', None, False), 'created_at': ('created_at', None, False), 'entrypoint': ('entrypoint', None, False), 'failed': ('failed', None, False), 'finished_at': ('finished_at', None, False), 'function_id': ('function_id', None, False), 'id': ('id', None, False), 'items': ('items_', 'BatchItem', True), 'max_retries': ('max_retries', None, False), 'project_id': ('project_id', None, False), 'retried': ('retried', None, False), 'snapshot_id': ('snapshot_id', None, False), 'status': ('status', None, False), 'succeeded': ('succeeded', None, False), 'template': ('template', None, False), 'total': ('total', None, False)}

    @property
    def code(self) -> Optional[str]:
        return self._get('code', None, False)

    @property
    def command(self) -> Optional[str]:
        return self._get('command', None, False)

    @property
    def completed(self) -> Optional[int]:
        return self._get('completed', None, False)

    @property
    def concurrency(self) -> Optional[int]:
        return self._get('concurrency', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def entrypoint(self) -> Optional[str]:
        return self._get('entrypoint', None, False)

    @property
    def failed(self) -> Optional[int]:
        return self._get('failed', None, False)

    @property
    def finished_at(self) -> Optional[str]:
        return self._get('finished_at', None, False)

    @property
    def function_id(self) -> Optional[str]:
        return self._get('function_id', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def items_(self) -> Optional[List["BatchItem"]]:
        return self._get('items', "BatchItem", True)

    @property
    def max_retries(self) -> Optional[int]:
        return self._get('max_retries', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def retried(self) -> Optional[int]:
        return self._get('retried', None, False)

    @property
    def snapshot_id(self) -> Optional[str]:
        return self._get('snapshot_id', None, False)

    @property
    def status(self) -> Optional[str]:
        """queued | running | completed | partial_failure | cancelled"""
        return self._get('status', None, False)

    @property
    def succeeded(self) -> Optional[int]:
        return self._get('succeeded', None, False)

    @property
    def template(self) -> Optional[str]:
        return self._get('template', None, False)

    @property
    def total(self) -> Optional[int]:
        return self._get('total', None, False)



@register
class BillingBilledEvent(Model):
    _fields = {'cpu_count': ('cpu_count', None, False), 'disk_mb': ('disk_mb', None, False), 'event': ('event', None, False), 'memory_mb': ('memory_mb', None, False), 'reason': ('reason', None, False), 'sandbox_id': ('sandbox_id', None, False), 'template_id': ('template_id', None, False), 'timestamp': ('timestamp', None, False)}

    @property
    def cpu_count(self) -> Optional[int]:
        return self._get('cpu_count', None, False)

    @property
    def disk_mb(self) -> Optional[int]:
        return self._get('disk_mb', None, False)

    @property
    def event(self) -> Optional[str]:
        return self._get('event', None, False)

    @property
    def memory_mb(self) -> Optional[int]:
        return self._get('memory_mb', None, False)

    @property
    def reason(self) -> Optional[str]:
        return self._get('reason', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def timestamp(self) -> Optional[str]:
        return self._get('timestamp', None, False)



@register
class BillingSandboxMeter(Model):
    _fields = {'auto_pause': ('auto_pause', None, False), 'cost_usd': ('cost_usd', None, False), 'cpu_count': ('cpu_count', None, False), 'disk_mb': ('disk_mb', None, False), 'last_tick_at': ('last_tick_at', None, False), 'memory_mb': ('memory_mb', None, False), 'paused_seconds': ('paused_seconds', None, False), 'project_id': ('project_id', None, False), 'running_seconds': ('running_seconds', None, False), 'sandbox_id': ('sandbox_id', None, False), 'started_at': ('started_at', None, False), 'state': ('state', None, False), 'storage_cost_usd': ('storage_cost_usd', None, False), 'template_id': ('template_id', None, False), 'timeout_at': ('timeout_at', None, False)}

    @property
    def auto_pause(self) -> Optional[bool]:
        return self._get('auto_pause', None, False)

    @property
    def cost_usd(self) -> Optional[float]:
        return self._get('cost_usd', None, False)

    @property
    def cpu_count(self) -> Optional[int]:
        return self._get('cpu_count', None, False)

    @property
    def disk_mb(self) -> Optional[int]:
        return self._get('disk_mb', None, False)

    @property
    def last_tick_at(self) -> Optional[str]:
        return self._get('last_tick_at', None, False)

    @property
    def memory_mb(self) -> Optional[int]:
        return self._get('memory_mb', None, False)

    @property
    def paused_seconds(self) -> Optional[float]:
        return self._get('paused_seconds', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def running_seconds(self) -> Optional[float]:
        return self._get('running_seconds', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def started_at(self) -> Optional[str]:
        return self._get('started_at', None, False)

    @property
    def state(self) -> Optional[str]:
        return self._get('state', None, False)

    @property
    def storage_cost_usd(self) -> Optional[float]:
        return self._get('storage_cost_usd', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def timeout_at(self) -> Optional[str]:
        return self._get('timeout_at', None, False)



@register
class BrokerAuditChRow(Model):
    _fields = {'hash': ('hash', None, False), 'host': ('host', None, False), 'injected_secrets': ('injected_secrets', None, False), 'kind': ('kind', None, False), 'method': ('method', None, False), 'mode': ('mode', None, False), 'path': ('path', None, False), 'prev_hash': ('prev_hash', None, False), 'reason': ('reason', None, False), 'redacted_count': ('redacted_count', None, False), 'resolved_ip': ('resolved_ip', None, False), 'sandbox_id': ('sandbox_id', None, False), 'seq': ('seq', None, False), 'src_ip': ('src_ip', None, False), 'status_code': ('status_code', None, False), 'ts': ('ts', None, False)}

    @property
    def hash(self) -> Optional[str]:
        return self._get('hash', None, False)

    @property
    def host(self) -> Optional[str]:
        return self._get('host', None, False)

    @property
    def injected_secrets(self) -> Optional[List[str]]:
        return self._get('injected_secrets', None, False)

    @property
    def kind(self) -> Optional[str]:
        return self._get('kind', None, False)

    @property
    def method(self) -> Optional[str]:
        return self._get('method', None, False)

    @property
    def mode(self) -> Optional[str]:
        return self._get('mode', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def prev_hash(self) -> Optional[str]:
        return self._get('prev_hash', None, False)

    @property
    def reason(self) -> Optional[str]:
        return self._get('reason', None, False)

    @property
    def redacted_count(self) -> Optional[int]:
        return self._get('redacted_count', None, False)

    @property
    def resolved_ip(self) -> Optional[str]:
        return self._get('resolved_ip', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def seq(self) -> Optional[int]:
        return self._get('seq', None, False)

    @property
    def src_ip(self) -> Optional[str]:
        return self._get('src_ip', None, False)

    @property
    def status_code(self) -> Optional[int]:
        return self._get('status_code', None, False)

    @property
    def ts(self) -> Optional[str]:
        return self._get('ts', None, False)



@register
class BrokerAuditCheckpoint(Model):
    _fields = {'ed25519_pub_b64': ('ed25519_pub_b64', None, False), 'ed25519_sig_b64': ('ed25519_sig_b64', None, False), 'head_hash': ('head_hash', None, False), 'seq': ('seq', None, False), 'ts': ('ts', None, False)}

    @property
    def ed25519_pub_b64(self) -> Optional[str]:
        return self._get('ed25519_pub_b64', None, False)

    @property
    def ed25519_sig_b64(self) -> Optional[str]:
        return self._get('ed25519_sig_b64', None, False)

    @property
    def head_hash(self) -> Optional[str]:
        return self._get('head_hash', None, False)

    @property
    def seq(self) -> Optional[int]:
        return self._get('seq', None, False)

    @property
    def ts(self) -> Optional[str]:
        return self._get('ts', None, False)



@register
class BrokerAuditEvent(Model):
    _fields = {'hash': ('hash', None, False), 'host': ('host', None, False), 'injected_secrets': ('injected_secrets', None, False), 'kind': ('kind', None, False), 'meta': ('meta', None, False), 'method': ('method', None, False), 'mode': ('mode', None, False), 'path': ('path', None, False), 'prev_hash': ('prev_hash', None, False), 'reason': ('reason', None, False), 'redacted_count': ('redacted_count', None, False), 'resolved_ip': ('resolved_ip', None, False), 'sandbox_id': ('sandbox_id', None, False), 'seq': ('seq', None, False), 'src_ip': ('src_ip', None, False), 'status_code': ('status_code', None, False), 'ts': ('ts', None, False)}

    @property
    def hash(self) -> Optional[str]:
        return self._get('hash', None, False)

    @property
    def host(self) -> Optional[str]:
        return self._get('host', None, False)

    @property
    def injected_secrets(self) -> Optional[List[str]]:
        return self._get('injected_secrets', None, False)

    @property
    def kind(self) -> Optional[str]:
        return self._get('kind', None, False)

    @property
    def meta(self) -> Optional[Dict[str, str]]:
        return self._get('meta', None, False)

    @property
    def method(self) -> Optional[str]:
        return self._get('method', None, False)

    @property
    def mode(self) -> Optional[str]:
        return self._get('mode', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def prev_hash(self) -> Optional[str]:
        return self._get('prev_hash', None, False)

    @property
    def reason(self) -> Optional[str]:
        return self._get('reason', None, False)

    @property
    def redacted_count(self) -> Optional[int]:
        return self._get('redacted_count', None, False)

    @property
    def resolved_ip(self) -> Optional[str]:
        return self._get('resolved_ip', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def seq(self) -> Optional[int]:
        return self._get('seq', None, False)

    @property
    def src_ip(self) -> Optional[str]:
        return self._get('src_ip', None, False)

    @property
    def status_code(self) -> Optional[int]:
        return self._get('status_code', None, False)

    @property
    def ts(self) -> Optional[str]:
        return self._get('ts', None, False)



@register
class BrokerAuditVerificationResult(Model):
    _fields = {'checkpoint': ('checkpoint', 'BrokerAuditCheckpoint', False), 'error': ('error', None, False), 'head_hash': ('head_hash', None, False), 'record_count': ('record_count', None, False), 'valid': ('valid', None, False)}

    @property
    def checkpoint(self) -> Optional["BrokerAuditCheckpoint"]:
        return self._get('checkpoint', "BrokerAuditCheckpoint", False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)

    @property
    def head_hash(self) -> Optional[str]:
        return self._get('head_hash', None, False)

    @property
    def record_count(self) -> Optional[int]:
        return self._get('record_count', None, False)

    @property
    def valid(self) -> Optional[bool]:
        return self._get('valid', None, False)



@register
class BrokerHTTPRule(Model):
    _fields = {'domain': ('domain', None, False), 'methods': ('methods', None, False), 'path_prefixes': ('path_prefixes', None, False), 'effect': ('effect', None, False)}

    @property
    def domain(self) -> Optional[str]:
        return self._get('domain', None, False)

    @property
    def methods(self) -> Optional[List[str]]:
        return self._get('methods', None, False)

    @property
    def path_prefixes(self) -> Optional[List[str]]:
        return self._get('path_prefixes', None, False)

    @property
    def effect(self) -> Optional[str]:
        return self._get('effect', None, False)



@register
class BrokerPolicy(Model):
    _fields = {'deny_all': ('deny_all', None, False), 'allowed_domains': ('allowed_domains', None, False), 'allowed_cidrs': ('allowed_cidrs', None, False), 'denied_cidrs': ('denied_cidrs', None, False), 'allow_private_cidrs': ('allow_private_cidrs', None, False), 'upstream_proxy_url': ('upstream_proxy_url', None, False), 'approval_domains': ('approval_domains', None, False), 'approval_webhook': ('approval_webhook', None, False), 'inspect_l7': ('inspect_l7', None, False), 'call_budget': ('call_budget', None, False), 'http_rules': ('http_rules', 'BrokerHTTPRule', True), 'max_request_bytes': ('max_request_bytes', None, False), 'max_response_bytes': ('max_response_bytes', None, False), 'secrets': ('secrets', None, False)}

    @property
    def deny_all(self) -> Optional[bool]:
        """Block all outbound egress."""
        return self._get('deny_all', None, False)

    @property
    def allowed_domains(self) -> Optional[List[str]]:
        return self._get('allowed_domains', None, False)

    @property
    def allowed_cidrs(self) -> Optional[List[str]]:
        return self._get('allowed_cidrs', None, False)

    @property
    def denied_cidrs(self) -> Optional[List[str]]:
        return self._get('denied_cidrs', None, False)

    @property
    def allow_private_cidrs(self) -> Optional[List[str]]:
        return self._get('allow_private_cidrs', None, False)

    @property
    def upstream_proxy_url(self) -> Optional[str]:
        return self._get('upstream_proxy_url', None, False)

    @property
    def approval_domains(self) -> Optional[List[str]]:
        """Domains requiring Human-in-the-Loop (HITL) approval before forwarding."""
        return self._get('approval_domains', None, False)

    @property
    def approval_webhook(self) -> Optional[str]:
        return self._get('approval_webhook', None, False)

    @property
    def inspect_l7(self) -> Optional[bool]:
        return self._get('inspect_l7', None, False)

    @property
    def call_budget(self) -> Optional[int]:
        return self._get('call_budget', None, False)

    @property
    def http_rules(self) -> Optional[List["BrokerHTTPRule"]]:
        return self._get('http_rules', "BrokerHTTPRule", True)

    @property
    def max_request_bytes(self) -> Optional[int]:
        return self._get('max_request_bytes', None, False)

    @property
    def max_response_bytes(self) -> Optional[int]:
        return self._get('max_response_bytes', None, False)

    @property
    def secrets(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('secrets', None, False)



@register
class BrokerPolicyHTTPRule(Model):
    _fields = {'action': ('action', None, False), 'host': ('host', None, False), 'max_request_bytes': ('max_request_bytes', None, False), 'max_response_bytes': ('max_response_bytes', None, False), 'methods': ('methods', None, False), 'path': ('path', None, False)}

    @property
    def action(self) -> Optional[str]:
        return self._get('action', None, False)

    @property
    def host(self) -> Optional[str]:
        return self._get('host', None, False)

    @property
    def max_request_bytes(self) -> Optional[int]:
        return self._get('max_request_bytes', None, False)

    @property
    def max_response_bytes(self) -> Optional[int]:
        return self._get('max_response_bytes', None, False)

    @property
    def methods(self) -> Optional[List[str]]:
        return self._get('methods', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)



@register
class BrokerPolicyPublicView(Model):
    _fields = {'active_conns': ('active_conns', None, False), 'allow_private_cidrs': ('allow_private_cidrs', None, False), 'allowed_cidrs': ('allowed_cidrs', None, False), 'allowed_domains': ('allowed_domains', None, False), 'approval_domains': ('approval_domains', None, False), 'call_budget': ('call_budget', None, False), 'calls_used': ('calls_used', None, False), 'denied_cidrs': ('denied_cidrs', None, False), 'deny_all': ('deny_all', None, False), 'http_rules': ('http_rules', 'BrokerPolicyHTTPRule', True), 'inspect_l7': ('inspect_l7', None, False), 'max_request_bytes': ('max_request_bytes', None, False), 'max_response_bytes': ('max_response_bytes', None, False), 'revoked': ('revoked', None, False), 'sandbox_id': ('sandbox_id', None, False), 'secret_backed_by': ('secret_backed_by', None, False), 'secret_names': ('secret_names', None, False)}

    @property
    def active_conns(self) -> Optional[int]:
        return self._get('active_conns', None, False)

    @property
    def allow_private_cidrs(self) -> Optional[List[str]]:
        return self._get('allow_private_cidrs', None, False)

    @property
    def allowed_cidrs(self) -> Optional[List[str]]:
        return self._get('allowed_cidrs', None, False)

    @property
    def allowed_domains(self) -> Optional[List[str]]:
        return self._get('allowed_domains', None, False)

    @property
    def approval_domains(self) -> Optional[List[str]]:
        return self._get('approval_domains', None, False)

    @property
    def call_budget(self) -> Optional[int]:
        return self._get('call_budget', None, False)

    @property
    def calls_used(self) -> Optional[int]:
        return self._get('calls_used', None, False)

    @property
    def denied_cidrs(self) -> Optional[List[str]]:
        return self._get('denied_cidrs', None, False)

    @property
    def deny_all(self) -> Optional[bool]:
        return self._get('deny_all', None, False)

    @property
    def http_rules(self) -> Optional[List["BrokerPolicyHTTPRule"]]:
        return self._get('http_rules', "BrokerPolicyHTTPRule", True)

    @property
    def inspect_l7(self) -> Optional[bool]:
        return self._get('inspect_l7', None, False)

    @property
    def max_request_bytes(self) -> Optional[int]:
        return self._get('max_request_bytes', None, False)

    @property
    def max_response_bytes(self) -> Optional[int]:
        return self._get('max_response_bytes', None, False)

    @property
    def revoked(self) -> Optional[bool]:
        return self._get('revoked', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def secret_backed_by(self) -> Optional[str]:
        return self._get('secret_backed_by', None, False)

    @property
    def secret_names(self) -> Optional[List[str]]:
        return self._get('secret_names', None, False)



@register
class BuildLogEvent(Model):
    _fields = {'type': ('type', None, False), 'line': ('line', None, False), 'status': ('status', None, False), 'template_id': ('template_id', None, False), 'error': ('error', None, False)}

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def line(self) -> Optional[str]:
        return self._get('line', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)



@register
class RegistryAuth(Model):
    _fields = {'password': ('password', None, False), 'username': ('username', None, False)}

    @property
    def password(self) -> Optional[str]:
        return self._get('password', None, False)

    @property
    def username(self) -> Optional[str]:
        return self._get('username', None, False)



@register
class DeclarativeImageSpec(Model):
    _fields = {'apt': ('apt', None, False), 'base': ('base', None, False), 'entrypoint': ('entrypoint', None, False), 'env': ('env', None, False), 'from_registry': ('from_registry', None, False), 'name': ('name', None, False), 'npm': ('npm', None, False), 'pip': ('pip', None, False), 'registry_auth': ('registry_auth', 'RegistryAuth', False), 'registry_id': ('registry_id', None, False), 'run': ('run', None, False), 'ttl_hours': ('ttl_hours', None, False), 'workdir': ('workdir', None, False)}

    @property
    def apt(self) -> Optional[List[str]]:
        return self._get('apt', None, False)

    @property
    def base(self) -> Optional[str]:
        return self._get('base', None, False)

    @property
    def entrypoint(self) -> Optional[str]:
        return self._get('entrypoint', None, False)

    @property
    def env(self) -> Optional[Dict[str, str]]:
        return self._get('env', None, False)

    @property
    def from_registry(self) -> Optional[str]:
        return self._get('from_registry', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def npm(self) -> Optional[List[str]]:
        return self._get('npm', None, False)

    @property
    def pip(self) -> Optional[List[str]]:
        return self._get('pip', None, False)

    @property
    def registry_auth(self) -> Optional["RegistryAuth"]:
        return self._get('registry_auth', "RegistryAuth", False)

    @property
    def registry_id(self) -> Optional[str]:
        return self._get('registry_id', None, False)

    @property
    def run(self) -> Optional[List[str]]:
        return self._get('run', None, False)

    @property
    def ttl_hours(self) -> Optional[int]:
        return self._get('ttl_hours', None, False)

    @property
    def workdir(self) -> Optional[str]:
        return self._get('workdir', None, False)



@register
class BuiltImage(Model):
    _fields = {'base': ('base', None, False), 'build_log': ('build_log', None, False), 'build_time_ms': ('build_time_ms', None, False), 'built_template_id': ('built_template_id', None, False), 'created_at': ('created_at', None, False), 'expires_at': ('expires_at', None, False), 'from_registry': ('from_registry', None, False), 'id': ('id', None, False), 'layer_bytes': ('layer_bytes', None, False), 'name': ('name', None, False), 'project_id': ('project_id', None, False), 'spec': ('spec', 'DeclarativeImageSpec', False), 'spec_hash': ('spec_hash', None, False), 'template_alias': ('template_alias', None, False)}

    @property
    def base(self) -> Optional[str]:
        return self._get('base', None, False)

    @property
    def build_log(self) -> Optional[str]:
        return self._get('build_log', None, False)

    @property
    def build_time_ms(self) -> Optional[int]:
        return self._get('build_time_ms', None, False)

    @property
    def built_template_id(self) -> Optional[str]:
        return self._get('built_template_id', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def from_registry(self) -> Optional[str]:
        return self._get('from_registry', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def layer_bytes(self) -> Optional[int]:
        return self._get('layer_bytes', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def spec(self) -> Optional["DeclarativeImageSpec"]:
        return self._get('spec', "DeclarativeImageSpec", False)

    @property
    def spec_hash(self) -> Optional[str]:
        return self._get('spec_hash', None, False)

    @property
    def template_alias(self) -> Optional[str]:
        return self._get('template_alias', None, False)



@register
class Chart(Model):
    """Structured data behind a matplotlib figure, sent with its PNG (Python only). `superchart` holds one Chart per subplot in `elements`; `composite` mixes kinds on one axes and tags each element with its `type`."""
    _fields = {'type': ('type', None, False), 'title': ('title', None, False), 'elements': ('elements', None, False), 'x_label': ('x_label', None, False), 'y_label': ('y_label', None, False), 'x_unit': ('x_unit', None, False), 'y_unit': ('y_unit', None, False), 'x_scale': ('x_scale', None, False), 'y_scale': ('y_scale', None, False), 'x_ticks': ('x_ticks', None, False), 'x_tick_labels': ('x_tick_labels', None, False), 'y_ticks': ('y_ticks', None, False), 'y_tick_labels': ('y_tick_labels', None, False), 'orientation': ('orientation', None, False)}

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def elements(self) -> Optional[List[Dict[str, Any]]]:
        """line/scatter: {label, points: [[x, y], ...]}; bar: {label, group, value}; pie: {label, angle, radius}; superchart: Chart."""
        return self._get('elements', None, False)

    @property
    def x_label(self) -> Optional[str]:
        return self._get('x_label', None, False)

    @property
    def y_label(self) -> Optional[str]:
        return self._get('y_label', None, False)

    @property
    def x_unit(self) -> Optional[str]:
        """Parsed from a trailing `(unit)` or `[unit]` in the axis label."""
        return self._get('x_unit', None, False)

    @property
    def y_unit(self) -> Optional[str]:
        return self._get('y_unit', None, False)

    @property
    def x_scale(self) -> Optional[str]:
        """`linear`, `log`, `symlog`, `logit` or `datetime` (x values are then ISO-8601 strings)."""
        return self._get('x_scale', None, False)

    @property
    def y_scale(self) -> Optional[str]:
        return self._get('y_scale', None, False)

    @property
    def x_ticks(self) -> Optional[List[Any]]:
        return self._get('x_ticks', None, False)

    @property
    def x_tick_labels(self) -> Optional[List[str]]:
        return self._get('x_tick_labels', None, False)

    @property
    def y_ticks(self) -> Optional[List[Any]]:
        return self._get('y_ticks', None, False)

    @property
    def y_tick_labels(self) -> Optional[List[str]]:
        return self._get('y_tick_labels', None, False)

    @property
    def orientation(self) -> Optional[str]:
        """Set for horizontal bar charts."""
        return self._get('orientation', None, False)



@register
class CheckpointRecord(Model):
    _fields = {'backend': ('backend', None, False), 'created_at': ('created_at', None, False), 'description': ('description', None, False), 'encrypted': ('encrypted', None, False), 'id': ('id', None, False), 'label': ('label', None, False), 'parent_checkpoint_id': ('parent_checkpoint_id', None, False), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'sha256': ('sha256', None, False), 'size_bytes': ('size_bytes', None, False), 'snapshot_key': ('snapshot_key', None, False), 'template_id': ('template_id', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def backend(self) -> Optional[str]:
        return self._get('backend', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def encrypted(self) -> Optional[bool]:
        return self._get('encrypted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def label(self) -> Optional[str]:
        return self._get('label', None, False)

    @property
    def parent_checkpoint_id(self) -> Optional[str]:
        return self._get('parent_checkpoint_id', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def sha256(self) -> Optional[str]:
        return self._get('sha256', None, False)

    @property
    def size_bytes(self) -> Optional[int]:
        return self._get('size_bytes', None, False)

    @property
    def snapshot_key(self) -> Optional[str]:
        return self._get('snapshot_key', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class BucketMountInfo(Model):
    _fields = {'bucket': ('bucket', None, False), 'endpoint': ('endpoint', None, False), 'region': ('region', None, False), 'mount_path': ('mount_path', None, False), 'prefix': ('prefix', None, False), 'read_only': ('read_only', None, False), 'access_key_id': ('access_key_id', None, False), 'secret_access_key': ('secret_access_key', None, False), 'use_default_bucket': ('use_default_bucket', None, False)}

    @property
    def bucket(self) -> Optional[str]:
        return self._get('bucket', None, False)

    @property
    def endpoint(self) -> Optional[str]:
        return self._get('endpoint', None, False)

    @property
    def region(self) -> Optional[str]:
        return self._get('region', None, False)

    @property
    def mount_path(self) -> Optional[str]:
        return self._get('mount_path', None, False)

    @property
    def prefix(self) -> Optional[str]:
        return self._get('prefix', None, False)

    @property
    def read_only(self) -> Optional[bool]:
        return self._get('read_only', None, False)

    @property
    def access_key_id(self) -> Optional[str]:
        return self._get('access_key_id', None, False)

    @property
    def secret_access_key(self) -> Optional[str]:
        return self._get('secret_access_key', None, False)

    @property
    def use_default_bucket(self) -> Optional[bool]:
        return self._get('use_default_bucket', None, False)



@register
class BucketMount(Model):
    _fields = {'access_key_id': ('access_key_id', None, False), 'bucket': ('bucket', None, False), 'endpoint': ('endpoint', None, False), 'files_hydrated': ('files_hydrated', None, False), 'files_synced': ('files_synced', None, False), 'id': ('id', None, False), 'last_sync_at': ('last_sync_at', None, False), 'mount_path': ('mount_path', None, False), 'prefix': ('prefix', None, False), 'project_id': ('project_id', None, False), 'read_only': ('read_only', None, False), 'region': ('region', None, False), 'sandbox_id': ('sandbox_id', None, False), 'use_default_bucket': ('use_default_bucket', None, False)}

    @property
    def access_key_id(self) -> Optional[str]:
        return self._get('access_key_id', None, False)

    @property
    def bucket(self) -> Optional[str]:
        return self._get('bucket', None, False)

    @property
    def endpoint(self) -> Optional[str]:
        return self._get('endpoint', None, False)

    @property
    def files_hydrated(self) -> Optional[int]:
        return self._get('files_hydrated', None, False)

    @property
    def files_synced(self) -> Optional[int]:
        return self._get('files_synced', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def last_sync_at(self) -> Optional[str]:
        return self._get('last_sync_at', None, False)

    @property
    def mount_path(self) -> Optional[str]:
        return self._get('mount_path', None, False)

    @property
    def prefix(self) -> Optional[str]:
        return self._get('prefix', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def read_only(self) -> Optional[bool]:
        return self._get('read_only', None, False)

    @property
    def region(self) -> Optional[str]:
        return self._get('region', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def use_default_bucket(self) -> Optional[bool]:
        return self._get('use_default_bucket', None, False)



@register
class RichResult(Model):
    """One rich output of a code cell: a chart, `display()` call, table or the cell's final value."""
    _fields = {'type': ('type', None, False), 'data': ('data', None, False), 'is_main_result': ('is_main_result', None, False), 'chart': ('chart', 'Chart', False)}

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def data(self) -> Optional[str]:
        """Base64 for binary types (PNG, JPEG, PDF); text otherwise (JSON as a JSON string)."""
        return self._get('data', None, False)

    @property
    def is_main_result(self) -> Optional[bool]:
        """True for the representations of the cell's last expression."""
        return self._get('is_main_result', None, False)

    @property
    def chart(self) -> Optional["Chart"]:
        return self._get('chart', "Chart", False)



@register
class CodeRunResponse(Model):
    _fields = {'context_id': ('context_id', None, False), 'language': ('language', None, False), 'stdout': ('stdout', None, False), 'stderr': ('stderr', None, False), 'result': ('result', None, False), 'error': ('error', None, False), 'results': ('results', 'RichResult', True), 'duration_ms': ('duration_ms', None, False)}

    @property
    def context_id(self) -> Optional[str]:
        return self._get('context_id', None, False)

    @property
    def language(self) -> Optional[str]:
        return self._get('language', None, False)

    @property
    def stdout(self) -> Optional[str]:
        return self._get('stdout', None, False)

    @property
    def stderr(self) -> Optional[str]:
        return self._get('stderr', None, False)

    @property
    def result(self) -> Optional[str]:
        """Text form of the last expression's value (Python and JavaScript)."""
        return self._get('result', None, False)

    @property
    def error(self) -> Optional[str]:
        """Traceback or error message; bash reports `exit code N`."""
        return self._get('error', None, False)

    @property
    def results(self) -> Optional[List["RichResult"]]:
        return self._get('results', "RichResult", True)

    @property
    def duration_ms(self) -> Optional[int]:
        return self._get('duration_ms', None, False)



@register
class ComputeTierSpec(Model):
    """ComputeTierSpec describes a pre-baked instant Firecracker microVM size tier."""
    _fields = {'alias': ('alias', None, False), 'base_template': ('base_template', None, False), 'cpu_count': ('cpu_count', None, False), 'disk_mb': ('disk_mb', None, False), 'hourly_usd': ('hourly_usd', None, False), 'label': ('label', None, False), 'memory_mb': ('memory_mb', None, False), 'ready': ('ready', None, False)}

    @property
    def alias(self) -> Optional[str]:
        return self._get('alias', None, False)

    @property
    def base_template(self) -> Optional[str]:
        return self._get('base_template', None, False)

    @property
    def cpu_count(self) -> Optional[int]:
        return self._get('cpu_count', None, False)

    @property
    def disk_mb(self) -> Optional[int]:
        return self._get('disk_mb', None, False)

    @property
    def hourly_usd(self) -> Optional[float]:
        return self._get('hourly_usd', None, False)

    @property
    def label(self) -> Optional[str]:
        return self._get('label', None, False)

    @property
    def memory_mb(self) -> Optional[int]:
        return self._get('memory_mb', None, False)

    @property
    def ready(self) -> Optional[bool]:
        return self._get('ready', None, False)



@register
class CronRun(Model):
    _fields = {'duration_ms': ('duration_ms', None, False), 'error': ('error', None, False), 'output': ('output', None, False), 'run_id': ('run_id', None, False), 'started_at': ('started_at', None, False), 'status': ('status', None, False), 'trigger': ('trigger', None, False)}

    @property
    def duration_ms(self) -> Optional[int]:
        return self._get('duration_ms', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)

    @property
    def output(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('output', None, False)

    @property
    def run_id(self) -> Optional[str]:
        return self._get('run_id', None, False)

    @property
    def started_at(self) -> Optional[str]:
        return self._get('started_at', None, False)

    @property
    def status(self) -> Optional[str]:
        """succeeded | failed"""
        return self._get('status', None, False)

    @property
    def trigger(self) -> Optional[str]:
        """schedule | manual"""
        return self._get('trigger', None, False)



@register
class CronJob(Model):
    _fields = {'code': ('code', None, False), 'command': ('command', None, False), 'created_at': ('created_at', None, False), 'enabled': ('enabled', None, False), 'function_id': ('function_id', None, False), 'id': ('id', None, False), 'last_run_at': ('last_run_at', None, False), 'name': ('name', None, False), 'payload': ('payload', None, False), 'project_id': ('project_id', None, False), 'runs': ('runs', 'CronRun', True), 'schedule': ('schedule', None, False), 'target_type': ('target_type', None, False), 'template': ('template', None, False), 'timezone': ('timezone', None, False)}

    @property
    def code(self) -> Optional[str]:
        return self._get('code', None, False)

    @property
    def command(self) -> Optional[str]:
        return self._get('command', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def enabled(self) -> Optional[bool]:
        return self._get('enabled', None, False)

    @property
    def function_id(self) -> Optional[str]:
        return self._get('function_id', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def last_run_at(self) -> Optional[str]:
        return self._get('last_run_at', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def payload(self) -> Optional[Dict[str, Any]]:
        return self._get('payload', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def runs(self) -> Optional[List["CronRun"]]:
        return self._get('runs', "CronRun", True)

    @property
    def schedule(self) -> Optional[str]:
        """5-field cron e.g. "0 6 * * *" """
        return self._get('schedule', None, False)

    @property
    def target_type(self) -> Optional[str]:
        """"function" | "sandbox_command" | "sandbox_code" """
        return self._get('target_type', None, False)

    @property
    def template(self) -> Optional[str]:
        return self._get('template', None, False)

    @property
    def timezone(self) -> Optional[str]:
        """IANA e.g. "Europe/Berlin" """
        return self._get('timezone', None, False)



@register
class CustomDomainRecord(Model):
    _fields = {'cloudflare_hostname_id': ('cloudflare_hostname_id', None, False), 'cname_target': ('cname_target', None, False), 'created_at': ('created_at', None, False), 'domain': ('domain', None, False), 'id': ('id', None, False), 'ownership_verification': ('ownership_verification', None, False), 'project_id': ('project_id', None, False), 'ssl_status': ('ssl_status', None, False), 'ssl_validation_records': ('ssl_validation_records', None, False), 'status': ('status', None, False), 'updated_at': ('updated_at', None, False), 'validation_method': ('validation_method', None, False), 'verification_errors': ('verification_errors', None, False)}

    @property
    def cloudflare_hostname_id(self) -> Optional[str]:
        return self._get('cloudflare_hostname_id', None, False)

    @property
    def cname_target(self) -> Optional[str]:
        return self._get('cname_target', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def domain(self) -> Optional[str]:
        return self._get('domain', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def ownership_verification(self) -> Optional[Dict[str, str]]:
        return self._get('ownership_verification', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def ssl_status(self) -> Optional[str]:
        """pending_validation | active | initializing | manual"""
        return self._get('ssl_status', None, False)

    @property
    def ssl_validation_records(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('ssl_validation_records', None, False)

    @property
    def status(self) -> Optional[str]:
        """pending | active | failed | manual_dns"""
        return self._get('status', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)

    @property
    def validation_method(self) -> Optional[str]:
        """http | txt"""
        return self._get('validation_method', None, False)

    @property
    def verification_errors(self) -> Optional[List[str]]:
        return self._get('verification_errors', None, False)



@register
class DesktopSize(Model):
    _fields = {'width': ('width', None, False), 'height': ('height', None, False)}

    @property
    def width(self) -> Optional[int]:
        return self._get('width', None, False)

    @property
    def height(self) -> Optional[int]:
        return self._get('height', None, False)



@register
class DesktopWindow(Model):
    _fields = {'id': ('id', None, False), 'title': ('title', None, False), 'app': ('app', None, False)}

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def app(self) -> Optional[str]:
        """WM_CLASS instance name."""
        return self._get('app', None, False)



@register
class WorkflowInfo(Model):
    _fields = {'code': ('code', None, False), 'created_at': ('created_at', None, False), 'entrypoint': ('entrypoint', None, False), 'env': ('env', None, False), 'id': ('id', None, False), 'idle_scale_to_zero_sec': ('idle_scale_to_zero_sec', None, False), 'max_retries': ('max_retries', None, False), 'name': ('name', None, False), 'pip': ('pip', None, False), 'project_id': ('project_id', None, False), 'runs_total': ('runs_total', None, False), 'slug': ('slug', None, False), 'template': ('template', None, False), 'timeout_sec': ('timeout_sec', None, False), 'updated_at': ('updated_at', None, False), 'warm_image_id': ('warm_image_id', None, False), 'warm_sandbox_id': ('warm_sandbox_id', None, False)}

    @property
    def code(self) -> Optional[str]:
        return self._get('code', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def entrypoint(self) -> Optional[str]:
        return self._get('entrypoint', None, False)

    @property
    def env(self) -> Optional[Dict[str, str]]:
        return self._get('env', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def idle_scale_to_zero_sec(self) -> Optional[int]:
        return self._get('idle_scale_to_zero_sec', None, False)

    @property
    def max_retries(self) -> Optional[int]:
        return self._get('max_retries', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def pip(self) -> Optional[List[str]]:
        return self._get('pip', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def runs_total(self) -> Optional[int]:
        return self._get('runs_total', None, False)

    @property
    def slug(self) -> Optional[str]:
        return self._get('slug', None, False)

    @property
    def template(self) -> Optional[str]:
        return self._get('template', None, False)

    @property
    def timeout_sec(self) -> Optional[int]:
        return self._get('timeout_sec', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)

    @property
    def warm_image_id(self) -> Optional[str]:
        return self._get('warm_image_id', None, False)

    @property
    def warm_sandbox_id(self) -> Optional[str]:
        return self._get('warm_sandbox_id', None, False)



@register
class ExaSearchResponseResults(Model):
    _fields = {'id': ('id', None, False), 'url': ('url', None, False), 'title': ('title', None, False), 'publishedDate': ('published_date', None, False), 'author': ('author', None, False), 'score': ('score', None, False), 'text': ('text', None, False), 'highlights': ('highlights', None, False), 'summary': ('summary', None, False)}

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def published_date(self) -> Optional[str]:
        return self._get('publishedDate', None, False)

    @property
    def author(self) -> Optional[str]:
        return self._get('author', None, False)

    @property
    def score(self) -> Optional[float]:
        return self._get('score', None, False)

    @property
    def text(self) -> Optional[str]:
        """Page text, when `contents.text` was requested."""
        return self._get('text', None, False)

    @property
    def highlights(self) -> Optional[List[str]]:
        return self._get('highlights', None, False)

    @property
    def summary(self) -> Optional[str]:
        return self._get('summary', None, False)



@register
class ExaSearchResponse(Model):
    """Exa `/search` response, passed through unchanged. See https://docs.exa.ai/reference/search."""
    _fields = {'requestId': ('request_id', None, False), 'resolvedSearchType': ('resolved_search_type', None, False), 'results': ('results', 'ExaSearchResponseResults', True), 'costDollars': ('cost_dollars', None, False)}

    @property
    def request_id(self) -> Optional[str]:
        return self._get('requestId', None, False)

    @property
    def resolved_search_type(self) -> Optional[str]:
        """`neural` or `keyword` when `type` was `auto`."""
        return self._get('resolvedSearchType', None, False)

    @property
    def results(self) -> Optional[List["ExaSearchResponseResults"]]:
        return self._get('results', "ExaSearchResponseResults", True)

    @property
    def cost_dollars(self) -> Optional[Dict[str, Any]]:
        return self._get('costDollars', None, False)



@register
class ExitSnapshotRecord(Model):
    _fields = {'archive_id': ('archive_id', None, False), 'captured_at': ('captured_at', None, False), 'id': ('id', None, False), 'mode': ('mode', None, False), 'project_id': ('project_id', None, False), 'reason': ('reason', None, False), 'sandbox_id': ('sandbox_id', None, False), 'snapshot_id': ('snapshot_id', None, False), 'template_id': ('template_id', None, False)}

    @property
    def archive_id(self) -> Optional[str]:
        return self._get('archive_id', None, False)

    @property
    def captured_at(self) -> Optional[str]:
        return self._get('captured_at', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def mode(self) -> Optional[str]:
        """memory_snapshot | archive"""
        return self._get('mode', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def reason(self) -> Optional[str]:
        """delete | max_lifetime | idle_timeout | oom_or_exit"""
        return self._get('reason', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def snapshot_id(self) -> Optional[str]:
        return self._get('snapshot_id', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)



@register
class FileWriteResult(Model):
    _fields = {'path': ('path', None, False), 'bytes': ('bytes', None, False)}

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def bytes(self) -> Optional[int]:
        """Bytes written (after gzip decoding)."""
        return self._get('bytes', None, False)



@register
class ImageSpecRegistryAuth(Model):
    _fields = {'username': ('username', None, False), 'password': ('password', None, False)}

    @property
    def username(self) -> Optional[str]:
        return self._get('username', None, False)

    @property
    def password(self) -> Optional[str]:
        return self._get('password', None, False)



@register
class ImageSpec(Model):
    _fields = {'name': ('name', None, False), 'base': ('base', None, False), 'from_registry': ('from_registry', None, False), 'registry_auth': ('registry_auth', 'ImageSpecRegistryAuth', False), 'apt': ('apt', None, False), 'pip': ('pip', None, False), 'npm': ('npm', None, False), 'run': ('run', None, False), 'env': ('env', None, False), 'workdir': ('workdir', None, False), 'ttl_hours': ('ttl_hours', None, False)}

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def base(self) -> Optional[str]:
        return self._get('base', None, False)

    @property
    def from_registry(self) -> Optional[str]:
        return self._get('from_registry', None, False)

    @property
    def registry_auth(self) -> Optional["ImageSpecRegistryAuth"]:
        return self._get('registry_auth', "ImageSpecRegistryAuth", False)

    @property
    def apt(self) -> Optional[List[str]]:
        return self._get('apt', None, False)

    @property
    def pip(self) -> Optional[List[str]]:
        return self._get('pip', None, False)

    @property
    def npm(self) -> Optional[List[str]]:
        return self._get('npm', None, False)

    @property
    def run(self) -> Optional[List[str]]:
        return self._get('run', None, False)

    @property
    def env(self) -> Optional[Dict[str, str]]:
        return self._get('env', None, False)

    @property
    def workdir(self) -> Optional[str]:
        return self._get('workdir', None, False)

    @property
    def ttl_hours(self) -> Optional[int]:
        return self._get('ttl_hours', None, False)



@register
class IntegrationCatalogEntry(Model):
    _fields = {'auth_scheme': ('auth_scheme', None, False), 'category': ('category', None, False), 'description': ('description', None, False), 'name': ('name', None, False), 'sample_actions': ('sample_actions', None, False), 'slug': ('slug', None, False)}

    @property
    def auth_scheme(self) -> Optional[str]:
        return self._get('auth_scheme', None, False)

    @property
    def category(self) -> Optional[str]:
        return self._get('category', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def sample_actions(self) -> Optional[List[str]]:
        return self._get('sample_actions', None, False)

    @property
    def slug(self) -> Optional[str]:
        return self._get('slug', None, False)



@register
class LifecyclePolicy(Model):
    _fields = {'auto_archive_minutes': ('auto_archive_minutes', None, False), 'auto_delete_minutes': ('auto_delete_minutes', None, False), 'auto_delete_seconds': ('auto_delete_seconds', None, False), 'created_at': ('created_at', None, False), 'exit_snapshot': ('exit_snapshot', None, False), 'idle_timeout_sec': ('idle_timeout_sec', None, False), 'last_activity_at': ('last_activity_at', None, False), 'max_lifetime_sec': ('max_lifetime_sec', None, False), 'paused_at': ('paused_at', None, False), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'template_id': ('template_id', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def auto_archive_minutes(self) -> Optional[int]:
        return self._get('auto_archive_minutes', None, False)

    @property
    def auto_delete_minutes(self) -> Optional[int]:
        return self._get('auto_delete_minutes', None, False)

    @property
    def auto_delete_seconds(self) -> Optional[int]:
        return self._get('auto_delete_seconds', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def exit_snapshot(self) -> Optional[bool]:
        return self._get('exit_snapshot', None, False)

    @property
    def idle_timeout_sec(self) -> Optional[int]:
        return self._get('idle_timeout_sec', None, False)

    @property
    def last_activity_at(self) -> Optional[str]:
        return self._get('last_activity_at', None, False)

    @property
    def max_lifetime_sec(self) -> Optional[int]:
        return self._get('max_lifetime_sec', None, False)

    @property
    def paused_at(self) -> Optional[str]:
        return self._get('paused_at', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class MCPServerSpec(Model):
    _fields = {'args': ('args', None, False), 'command': ('command', None, False), 'env': ('env', None, False), 'headers': ('headers', None, False), 'name': ('name', None, False), 'transport': ('transport', None, False), 'url': ('url', None, False)}

    @property
    def args(self) -> Optional[List[str]]:
        return self._get('args', None, False)

    @property
    def command(self) -> Optional[str]:
        return self._get('command', None, False)

    @property
    def env(self) -> Optional[Dict[str, str]]:
        return self._get('env', None, False)

    @property
    def headers(self) -> Optional[Dict[str, str]]:
        return self._get('headers', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def transport(self) -> Optional[str]:
        """"stdio" | "http" """
        return self._get('transport', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class MeshPeer(Model):
    _fields = {'aliases': ('aliases', None, False), 'created_at': ('created_at', None, False), 'enabled': ('enabled', None, False), 'exposed_ports': ('exposed_ports', None, False), 'hostname': ('hostname', None, False), 'mesh_token': ('mesh_token', None, False), 'name': ('name', None, False), 'private_ip': ('private_ip', None, False), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'subnet_cidr': ('subnet_cidr', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def aliases(self) -> Optional[List[str]]:
        return self._get('aliases', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def enabled(self) -> Optional[bool]:
        return self._get('enabled', None, False)

    @property
    def exposed_ports(self) -> Optional[List[int]]:
        """empty = all non-control ports allowed"""
        return self._get('exposed_ports', None, False)

    @property
    def hostname(self) -> Optional[str]:
        """<name>.internal"""
        return self._get('hostname', None, False)

    @property
    def mesh_token(self) -> Optional[str]:
        return self._get('mesh_token', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def private_ip(self) -> Optional[str]:
        """10.240.<orgByte>.<hostOctet>"""
        return self._get('private_ip', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def subnet_cidr(self) -> Optional[str]:
        return self._get('subnet_cidr', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class ProcessEvent(Model):
    _fields = {'seq': ('seq', None, False), 'type': ('type', None, False), 'data': ('data', None, False), 'exit_code': ('exit_code', None, False), 'timed_out': ('timed_out', None, False), 'error': ('error', None, False)}

    @property
    def seq(self) -> Optional[int]:
        """Pass `offset=seq+1` to resume after this event."""
        return self._get('seq', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def data(self) -> Optional[str]:
        """Output text (UTF-8; invalid bytes replaced)."""
        return self._get('data', None, False)

    @property
    def exit_code(self) -> Optional[int]:
        return self._get('exit_code', None, False)

    @property
    def timed_out(self) -> Optional[bool]:
        return self._get('timed_out', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)



@register
class ProcessInfo(Model):
    _fields = {'pid': ('pid', None, False), 'tag': ('tag', None, False), 'command': ('command', None, False), 'running': ('running', None, False), 'exit_code': ('exit_code', None, False), 'timed_out': ('timed_out', None, False), 'error': ('error', None, False), 'started_at': ('started_at', None, False), 'ended_at': ('ended_at', None, False), 'stdout_bytes': ('stdout_bytes', None, False), 'stderr_bytes': ('stderr_bytes', None, False), 'truncated': ('truncated', None, False)}

    @property
    def pid(self) -> Optional[int]:
        return self._get('pid', None, False)

    @property
    def tag(self) -> Optional[str]:
        return self._get('tag', None, False)

    @property
    def command(self) -> Optional[str]:
        return self._get('command', None, False)

    @property
    def running(self) -> Optional[bool]:
        return self._get('running', None, False)

    @property
    def exit_code(self) -> Optional[int]:
        return self._get('exit_code', None, False)

    @property
    def timed_out(self) -> Optional[bool]:
        return self._get('timed_out', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)

    @property
    def started_at(self) -> Optional[str]:
        return self._get('started_at', None, False)

    @property
    def ended_at(self) -> Optional[str]:
        return self._get('ended_at', None, False)

    @property
    def stdout_bytes(self) -> Optional[int]:
        return self._get('stdout_bytes', None, False)

    @property
    def stderr_bytes(self) -> Optional[int]:
        return self._get('stderr_bytes', None, False)

    @property
    def truncated(self) -> Optional[bool]:
        """Older output was dropped (the buffer keeps the last 16 MiB)."""
        return self._get('truncated', None, False)



@register
class ProcessOutput(Model):
    _fields = {'stdout': ('stdout', None, False), 'stderr': ('stderr', None, False), 'running': ('running', None, False), 'exit_code': ('exit_code', None, False), 'timed_out': ('timed_out', None, False), 'truncated': ('truncated', None, False)}

    @property
    def stdout(self) -> Optional[str]:
        return self._get('stdout', None, False)

    @property
    def stderr(self) -> Optional[str]:
        return self._get('stderr', None, False)

    @property
    def running(self) -> Optional[bool]:
        return self._get('running', None, False)

    @property
    def exit_code(self) -> Optional[int]:
        return self._get('exit_code', None, False)

    @property
    def timed_out(self) -> Optional[bool]:
        return self._get('timed_out', None, False)

    @property
    def truncated(self) -> Optional[bool]:
        return self._get('truncated', None, False)



@register
class ProcessStarted(Model):
    _fields = {'pid': ('pid', None, False), 'tag': ('tag', None, False), 'command': ('command', None, False), 'started_at': ('started_at', None, False)}

    @property
    def pid(self) -> Optional[int]:
        return self._get('pid', None, False)

    @property
    def tag(self) -> Optional[str]:
        return self._get('tag', None, False)

    @property
    def command(self) -> Optional[str]:
        return self._get('command', None, False)

    @property
    def started_at(self) -> Optional[str]:
        return self._get('started_at', None, False)



@register
class ContainerRegistry(Model):
    _fields = {'created_at': ('created_at', None, False), 'has_credentials': ('has_credentials', None, False), 'id': ('id', None, False), 'is_default': ('is_default', None, False), 'name': ('name', None, False), 'project': ('project', None, False), 'project_id': ('project_id', None, False), 'provider': ('provider', None, False), 'role_arn': ('role_arn', None, False), 'url': ('url', None, False), 'username': ('username', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def has_credentials(self) -> Optional[bool]:
        return self._get('has_credentials', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def is_default(self) -> Optional[bool]:
        return self._get('is_default', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def project(self) -> Optional[str]:
        return self._get('project', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def provider(self) -> Optional[str]:
        return self._get('provider', None, False)

    @property
    def role_arn(self) -> Optional[str]:
        return self._get('role_arn', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def username(self) -> Optional[str]:
        return self._get('username', None, False)



@register
class MCPServerInfo(Model):
    _fields = {'args': ('args', None, False), 'command': ('command', None, False), 'env_keys': ('env_keys', None, False), 'header_keys': ('header_keys', None, False), 'name': ('name', None, False), 'transport': ('transport', None, False), 'url': ('url', None, False)}

    @property
    def args(self) -> Optional[List[str]]:
        return self._get('args', None, False)

    @property
    def command(self) -> Optional[str]:
        return self._get('command', None, False)

    @property
    def env_keys(self) -> Optional[List[str]]:
        return self._get('env_keys', None, False)

    @property
    def header_keys(self) -> Optional[List[str]]:
        return self._get('header_keys', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def transport(self) -> Optional[str]:
        return self._get('transport', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class OTelSettings(Model):
    _fields = {'enabled': ('enabled', None, False), 'endpoint': ('endpoint', None, False), 'header_keys': ('header_keys', None, False), 'project_id': ('project_id', None, False), 'protocol': ('protocol', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def enabled(self) -> Optional[bool]:
        return self._get('enabled', None, False)

    @property
    def endpoint(self) -> Optional[str]:
        return self._get('endpoint', None, False)

    @property
    def header_keys(self) -> Optional[List[str]]:
        return self._get('header_keys', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def protocol(self) -> Optional[str]:
        return self._get('protocol', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class OrgSecret(Model):
    _fields = {'allowed_hosts': ('allowed_hosts', None, False), 'auto_attach': ('auto_attach', None, False), 'backed_by': ('backed_by', None, False), 'created_at': ('created_at', None, False), 'description': ('description', None, False), 'header_name': ('header_name', None, False), 'header_prefix': ('header_prefix', None, False), 'name': ('name', None, False), 'project_id': ('project_id', None, False), 'require_hitl_approval': ('require_hitl_approval', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def allowed_hosts(self) -> Optional[List[str]]:
        return self._get('allowed_hosts', None, False)

    @property
    def auto_attach(self) -> Optional[bool]:
        return self._get('auto_attach', None, False)

    @property
    def backed_by(self) -> Optional[str]:
        return self._get('backed_by', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def header_name(self) -> Optional[str]:
        return self._get('header_name', None, False)

    @property
    def header_prefix(self) -> Optional[str]:
        return self._get('header_prefix', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def require_hitl_approval(self) -> Optional[bool]:
        return self._get('require_hitl_approval', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class PublicPort(Model):
    _fields = {'auto_wake': ('auto_wake', None, False), 'created_at': ('created_at', None, False), 'custom_host': ('custom_host', None, False), 'domain_id': ('domain_id', None, False), 'id': ('id', None, False), 'path_url': ('path_url', None, False), 'port': ('port', None, False), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'slug': ('slug', None, False), 'subdomain_url': ('subdomain_url', None, False), 'url': ('url', None, False), 'webhook_header': ('webhook_header', None, False), 'webhook_secret': ('webhook_secret', None, False)}

    @property
    def auto_wake(self) -> Optional[bool]:
        return self._get('auto_wake', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def custom_host(self) -> Optional[str]:
        return self._get('custom_host', None, False)

    @property
    def domain_id(self) -> Optional[str]:
        return self._get('domain_id', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def path_url(self) -> Optional[str]:
        return self._get('path_url', None, False)

    @property
    def port(self) -> Optional[int]:
        return self._get('port', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def slug(self) -> Optional[str]:
        return self._get('slug', None, False)

    @property
    def subdomain_url(self) -> Optional[str]:
        return self._get('subdomain_url', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def webhook_header(self) -> Optional[str]:
        """optional header name verified against WebhookSecret"""
        return self._get('webhook_header', None, False)

    @property
    def webhook_secret(self) -> Optional[str]:
        """never returned after create"""
        return self._get('webhook_secret', None, False)



@register
class ServiceSummary(Model):
    _fields = {'created_at': ('created_at', None, False), 'custom_domain': ('custom_domain', None, False), 'external_port': ('external_port', None, False), 'handlers': ('handlers', None, False), 'id': ('id', None, False), 'last_wake_ms': ('last_wake_ms', None, False), 'port': ('port', None, False), 'region': ('region', None, False), 'sandbox_id': ('sandbox_id', None, False), 'scale_to_zero': ('scale_to_zero', None, False), 'slug': ('slug', None, False), 'url': ('url', None, False), 'wake_count': ('wake_count', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def custom_domain(self) -> Optional[str]:
        return self._get('custom_domain', None, False)

    @property
    def external_port(self) -> Optional[int]:
        return self._get('external_port', None, False)

    @property
    def handlers(self) -> Optional[List[str]]:
        return self._get('handlers', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def last_wake_ms(self) -> Optional[int]:
        return self._get('last_wake_ms', None, False)

    @property
    def port(self) -> Optional[int]:
        return self._get('port', None, False)

    @property
    def region(self) -> Optional[str]:
        return self._get('region', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def scale_to_zero(self) -> Optional[bool]:
        return self._get('scale_to_zero', None, False)

    @property
    def slug(self) -> Optional[str]:
        return self._get('slug', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def wake_count(self) -> Optional[int]:
        return self._get('wake_count', None, False)



@register
class TLSCertificate(Model):
    _fields = {'common_name': ('common_name', None, False), 'created_at': ('created_at', None, False), 'has_private_key': ('has_private_key', None, False), 'id': ('id', None, False), 'issuer': ('issuer', None, False), 'name': ('name', None, False), 'not_after': ('not_after', None, False), 'project_id': ('project_id', None, False), 'region': ('region', None, False)}

    @property
    def common_name(self) -> Optional[str]:
        return self._get('common_name', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def has_private_key(self) -> Optional[bool]:
        return self._get('has_private_key', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def issuer(self) -> Optional[str]:
        return self._get('issuer', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def not_after(self) -> Optional[str]:
        return self._get('not_after', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def region(self) -> Optional[str]:
        return self._get('region', None, False)



@register
class AutoscalerInfo(Model):
    _fields = {'keep_warm_seconds': ('keep_warm_seconds', None, False), 'max_containers': ('max_containers', None, False), 'min_containers': ('min_containers', None, False), 'tasks_per_container': ('tasks_per_container', None, False)}

    @property
    def keep_warm_seconds(self) -> Optional[int]:
        return self._get('keep_warm_seconds', None, False)

    @property
    def max_containers(self) -> Optional[int]:
        return self._get('max_containers', None, False)

    @property
    def min_containers(self) -> Optional[int]:
        return self._get('min_containers', None, False)

    @property
    def tasks_per_container(self) -> Optional[int]:
        return self._get('tasks_per_container', None, False)



@register
class RegionStatus(Model):
    _fields = {'available_slots': ('available_slots', None, False), 'default': ('default', None, False), 'draining': ('draining', None, False), 'healthy': ('healthy', None, False), 'id': ('id', None, False), 'location': ('location', None, False), 'max_sandboxes': ('max_sandboxes', None, False), 'node_id': ('node_id', None, False), 'running_sandboxes': ('running_sandboxes', None, False)}

    @property
    def available_slots(self) -> Optional[int]:
        return self._get('available_slots', None, False)

    @property
    def default(self) -> Optional[bool]:
        return self._get('default', None, False)

    @property
    def draining(self) -> Optional[bool]:
        return self._get('draining', None, False)

    @property
    def healthy(self) -> Optional[bool]:
        return self._get('healthy', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def location(self) -> Optional[str]:
        return self._get('location', None, False)

    @property
    def max_sandboxes(self) -> Optional[int]:
        return self._get('max_sandboxes', None, False)

    @property
    def node_id(self) -> Optional[str]:
        return self._get('node_id', None, False)

    @property
    def running_sandboxes(self) -> Optional[int]:
        return self._get('running_sandboxes', None, False)



@register
class ObjectInfo(Model):
    _fields = {'backend': ('backend', None, False), 'encrypted': ('encrypted', None, False), 'etag': ('etag', None, False), 'key': ('key', None, False), 'last_modified': ('last_modified', None, False), 'size': ('size', None, False)}

    @property
    def backend(self) -> Optional[str]:
        return self._get('backend', None, False)

    @property
    def encrypted(self) -> Optional[bool]:
        return self._get('encrypted', None, False)

    @property
    def etag(self) -> Optional[str]:
        return self._get('etag', None, False)

    @property
    def key(self) -> Optional[str]:
        return self._get('key', None, False)

    @property
    def last_modified(self) -> Optional[str]:
        return self._get('last_modified', None, False)

    @property
    def size(self) -> Optional[int]:
        return self._get('size', None, False)



@register
class SandboxSummary(Model):
    _fields = {'sandboxID': ('sandbox_id', None, False), 'templateID': ('template_id', None, False), 'alias': ('alias', None, False), 'state': ('state', None, False), 'envdAccessToken': ('envd_access_token', None, False), 'cpuCount': ('cpu_count', None, False), 'memoryMB': ('memory_mb', None, False), 'startedAt': ('started_at', None, False), 'endAt': ('end_at', None, False), 'metadata': ('metadata', None, False)}

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandboxID', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('templateID', None, False)

    @property
    def alias(self) -> Optional[str]:
        return self._get('alias', None, False)

    @property
    def state(self) -> Optional[str]:
        return self._get('state', None, False)

    @property
    def envd_access_token(self) -> Optional[str]:
        return self._get('envdAccessToken', None, False)

    @property
    def cpu_count(self) -> Optional[int]:
        return self._get('cpuCount', None, False)

    @property
    def memory_mb(self) -> Optional[int]:
        return self._get('memoryMB', None, False)

    @property
    def started_at(self) -> Optional[str]:
        return self._get('startedAt', None, False)

    @property
    def end_at(self) -> Optional[str]:
        return self._get('endAt', None, False)

    @property
    def metadata(self) -> Optional[Dict[str, str]]:
        return self._get('metadata', None, False)



@register
class SandboxArchive(Model):
    _fields = {'archived_at': ('archived_at', None, False), 'backend': ('backend', None, False), 'delete_after': ('delete_after', None, False), 'encrypted': ('encrypted', None, False), 'id': ('id', None, False), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'size_bytes': ('size_bytes', None, False), 'snapshot_key': ('snapshot_key', None, False), 'template_id': ('template_id', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def archived_at(self) -> Optional[str]:
        return self._get('archived_at', None, False)

    @property
    def backend(self) -> Optional[str]:
        return self._get('backend', None, False)

    @property
    def delete_after(self) -> Optional[str]:
        return self._get('delete_after', None, False)

    @property
    def encrypted(self) -> Optional[bool]:
        return self._get('encrypted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def size_bytes(self) -> Optional[int]:
        return self._get('size_bytes', None, False)

    @property
    def snapshot_key(self) -> Optional[str]:
        return self._get('snapshot_key', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class SandboxAuditEntry(Model):
    _fields = {'data': ('data', None, False), 'event': ('event', None, False), 'hmac': ('hmac', None, False), 'prev_hash': ('prev_hash', None, False), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'seq': ('seq', None, False), 'ts': ('ts', None, False)}

    @property
    def data(self) -> Optional[Dict[str, Any]]:
        return self._get('data', None, False)

    @property
    def event(self) -> Optional[str]:
        return self._get('event', None, False)

    @property
    def hmac(self) -> Optional[str]:
        return self._get('hmac', None, False)

    @property
    def prev_hash(self) -> Optional[str]:
        return self._get('prev_hash', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def seq(self) -> Optional[int]:
        return self._get('seq', None, False)

    @property
    def ts(self) -> Optional[str]:
        return self._get('ts', None, False)



@register
class SandboxBackupRecord(Model):
    _fields = {'backend': ('backend', None, False), 'created_at': ('created_at', None, False), 'encrypted': ('encrypted', None, False), 'id': ('id', None, False), 'object_key': ('object_key', None, False), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'sha256': ('sha256', None, False), 'size_bytes': ('size_bytes', None, False), 'slot': ('slot', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def backend(self) -> Optional[str]:
        return self._get('backend', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def encrypted(self) -> Optional[bool]:
        return self._get('encrypted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def object_key(self) -> Optional[str]:
        return self._get('object_key', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def sha256(self) -> Optional[str]:
        return self._get('sha256', None, False)

    @property
    def size_bytes(self) -> Optional[int]:
        return self._get('size_bytes', None, False)

    @property
    def slot(self) -> Optional[str]:
        """on_demand | nightly-0 .. nightly-6"""
        return self._get('slot', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class SandboxIntegrationConnection(Model):
    _fields = {'created_at': ('created_at', None, False), 'entity_id': ('entity_id', None, False), 'external_id': ('external_id', None, False), 'id': ('id', None, False), 'label': ('label', None, False), 'project_id': ('project_id', None, False), 'redirect_url': ('redirect_url', None, False), 'sandbox_id': ('sandbox_id', None, False), 'status': ('status', None, False), 'toolkit': ('toolkit', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def entity_id(self) -> Optional[str]:
        return self._get('entity_id', None, False)

    @property
    def external_id(self) -> Optional[str]:
        return self._get('external_id', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def label(self) -> Optional[str]:
        return self._get('label', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def redirect_url(self) -> Optional[str]:
        return self._get('redirect_url', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def status(self) -> Optional[str]:
        """initiated | active | disconnected"""
        return self._get('status', None, False)

    @property
    def toolkit(self) -> Optional[str]:
        return self._get('toolkit', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class SandboxNetworkRule(Model):
    _fields = {'allow': ('allow', None, False), 'deny': ('deny', None, False), 'mode': ('mode', None, False)}

    @property
    def allow(self) -> Optional[List[str]]:
        """normalized domains, wildcards, and CIDRs"""
        return self._get('allow', None, False)

    @property
    def deny(self) -> Optional[List[str]]:
        """normalized denied CIDRs"""
        return self._get('deny', None, False)

    @property
    def mode(self) -> Optional[str]:
        """allow-all | deny-all | allowlist"""
        return self._get('mode', None, False)



@register
class SandboxSpendingRow(Model):
    _fields = {'compute_cost_usd': ('compute_cost_usd', None, False), 'cpu_count': ('cpu_count', None, False), 'cpu_seconds': ('cpu_seconds', None, False), 'disk_gb_seconds': ('disk_gb_seconds', None, False), 'disk_mb': ('disk_mb', None, False), 'last_tick_at': ('last_tick_at', None, False), 'memory_mb': ('memory_mb', None, False), 'paused_seconds': ('paused_seconds', None, False), 'ram_gb_seconds': ('ram_gb_seconds', None, False), 'running_seconds': ('running_seconds', None, False), 'sandbox_id': ('sandbox_id', None, False), 'started_at': ('started_at', None, False), 'state': ('state', None, False), 'storage_cost_usd': ('storage_cost_usd', None, False), 'template_id': ('template_id', None, False), 'total_cost_usd': ('total_cost_usd', None, False)}

    @property
    def compute_cost_usd(self) -> Optional[float]:
        return self._get('compute_cost_usd', None, False)

    @property
    def cpu_count(self) -> Optional[int]:
        return self._get('cpu_count', None, False)

    @property
    def cpu_seconds(self) -> Optional[float]:
        return self._get('cpu_seconds', None, False)

    @property
    def disk_gb_seconds(self) -> Optional[float]:
        return self._get('disk_gb_seconds', None, False)

    @property
    def disk_mb(self) -> Optional[int]:
        return self._get('disk_mb', None, False)

    @property
    def last_tick_at(self) -> Optional[str]:
        return self._get('last_tick_at', None, False)

    @property
    def memory_mb(self) -> Optional[int]:
        return self._get('memory_mb', None, False)

    @property
    def paused_seconds(self) -> Optional[float]:
        return self._get('paused_seconds', None, False)

    @property
    def ram_gb_seconds(self) -> Optional[float]:
        return self._get('ram_gb_seconds', None, False)

    @property
    def running_seconds(self) -> Optional[float]:
        return self._get('running_seconds', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def started_at(self) -> Optional[str]:
        return self._get('started_at', None, False)

    @property
    def state(self) -> Optional[str]:
        return self._get('state', None, False)

    @property
    def storage_cost_usd(self) -> Optional[float]:
        return self._get('storage_cost_usd', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def total_cost_usd(self) -> Optional[float]:
        return self._get('total_cost_usd', None, False)



@register
class SandboxTraceRow(Model):
    _fields = {'duration_ms': ('duration_ms', None, False), 'root_span': ('root_span', None, False), 'spans': ('spans', None, False), 'start_time': ('start_time', None, False), 'status': ('status', None, False), 'trace_id': ('trace_id', None, False)}

    @property
    def duration_ms(self) -> Optional[int]:
        return self._get('duration_ms', None, False)

    @property
    def root_span(self) -> Optional[str]:
        return self._get('root_span', None, False)

    @property
    def spans(self) -> Optional[int]:
        return self._get('spans', None, False)

    @property
    def start_time(self) -> Optional[str]:
        return self._get('start_time', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)

    @property
    def trace_id(self) -> Optional[str]:
        return self._get('trace_id', None, False)



@register
class ScaleToZeroConfig(Model):
    _fields = {'enabled': ('enabled', None, False), 'cooldown_seconds': ('cooldown_seconds', None, False), 'notify_ms': ('notify_ms', None, False), 'notify_command': ('notify_command', None, False), 'wake_timeout_seconds': ('wake_timeout_seconds', None, False), 'cooldown_time': ('cooldown_time', None, False), 'notify_time': ('notify_time', None, False), 'policy': ('policy', None, False)}

    @property
    def enabled(self) -> Optional[bool]:
        return self._get('enabled', None, False)

    @property
    def cooldown_seconds(self) -> Optional[int]:
        return self._get('cooldown_seconds', None, False)

    @property
    def notify_ms(self) -> Optional[int]:
        return self._get('notify_ms', None, False)

    @property
    def notify_command(self) -> Optional[str]:
        return self._get('notify_command', None, False)

    @property
    def wake_timeout_seconds(self) -> Optional[int]:
        return self._get('wake_timeout_seconds', None, False)

    @property
    def cooldown_time(self) -> Optional[int]:
        """alias"""
        return self._get('cooldown_time', None, False)

    @property
    def notify_time(self) -> Optional[int]:
        """alias"""
        return self._get('notify_time', None, False)

    @property
    def policy(self) -> Optional[str]:
        """optional Unikraft alias: "on" | "off" """
        return self._get('policy', None, False)



@register
class ScaleToZeroPolicy(Model):
    _fields = {'cooldown_seconds': ('cooldown_seconds', None, False), 'enabled': ('enabled', None, False), 'last_activity_at': ('last_activity_at', None, False), 'last_standby_at': ('last_standby_at', None, False), 'last_wake_at': ('last_wake_at', None, False), 'last_wake_latency_ms': ('last_wake_latency_ms', None, False), 'notify_command': ('notify_command', None, False), 'notify_ms': ('notify_ms', None, False), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'standby_count': ('standby_count', None, False), 'state': ('state', None, False), 'updated_at': ('updated_at', None, False), 'wake_count': ('wake_count', None, False), 'wake_timeout_seconds': ('wake_timeout_seconds', None, False)}

    @property
    def cooldown_seconds(self) -> Optional[int]:
        """idle seconds before auto-standby (0 = disabled)"""
        return self._get('cooldown_seconds', None, False)

    @property
    def enabled(self) -> Optional[bool]:
        return self._get('enabled', None, False)

    @property
    def last_activity_at(self) -> Optional[str]:
        return self._get('last_activity_at', None, False)

    @property
    def last_standby_at(self) -> Optional[str]:
        return self._get('last_standby_at', None, False)

    @property
    def last_wake_at(self) -> Optional[str]:
        return self._get('last_wake_at', None, False)

    @property
    def last_wake_latency_ms(self) -> Optional[int]:
        return self._get('last_wake_latency_ms', None, False)

    @property
    def notify_command(self) -> Optional[str]:
        """optional in-guest hook run before pause"""
        return self._get('notify_command', None, False)

    @property
    def notify_ms(self) -> Optional[int]:
        """pre-sleep warning lead time (0..30000ms)"""
        return self._get('notify_ms', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def standby_count(self) -> Optional[int]:
        return self._get('standby_count', None, False)

    @property
    def state(self) -> Optional[str]:
        """running | standby | waking"""
        return self._get('state', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)

    @property
    def wake_count(self) -> Optional[int]:
        return self._get('wake_count', None, False)

    @property
    def wake_timeout_seconds(self) -> Optional[int]:
        """max seconds to buffer incoming request (default 15)"""
        return self._get('wake_timeout_seconds', None, False)



@register
class ServerlessFunction(Model):
    _fields = {'code': ('code', None, False), 'created_at': ('created_at', None, False), 'endpoint_url': ('endpoint_url', None, False), 'entrypoint': ('entrypoint', None, False), 'env': ('env', None, False), 'id': ('id', None, False), 'idle_scale_to_zero_sec': ('idle_scale_to_zero_sec', None, False), 'invocations': ('invocations', None, False), 'last_invoked_at': ('last_invoked_at', None, False), 'mode': ('mode', None, False), 'name': ('name', None, False), 'pip': ('pip', None, False), 'project_id': ('project_id', None, False), 'public': ('public', None, False), 'slug': ('slug', None, False), 'template': ('template', None, False), 'timeout_sec': ('timeout_sec', None, False), 'updated_at': ('updated_at', None, False), 'warm_image_id': ('warm_image_id', None, False), 'warm_sandbox_id': ('warm_sandbox_id', None, False)}

    @property
    def code(self) -> Optional[str]:
        return self._get('code', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def endpoint_url(self) -> Optional[str]:
        return self._get('endpoint_url', None, False)

    @property
    def entrypoint(self) -> Optional[str]:
        return self._get('entrypoint', None, False)

    @property
    def env(self) -> Optional[Dict[str, str]]:
        return self._get('env', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def idle_scale_to_zero_sec(self) -> Optional[int]:
        return self._get('idle_scale_to_zero_sec', None, False)

    @property
    def invocations(self) -> Optional[int]:
        return self._get('invocations', None, False)

    @property
    def last_invoked_at(self) -> Optional[str]:
        return self._get('last_invoked_at', None, False)

    @property
    def mode(self) -> Optional[str]:
        """"function" | "web_endpoint" """
        return self._get('mode', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def pip(self) -> Optional[List[str]]:
        return self._get('pip', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def public(self) -> Optional[bool]:
        return self._get('public', None, False)

    @property
    def slug(self) -> Optional[str]:
        return self._get('slug', None, False)

    @property
    def template(self) -> Optional[str]:
        return self._get('template', None, False)

    @property
    def timeout_sec(self) -> Optional[int]:
        return self._get('timeout_sec', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)

    @property
    def warm_image_id(self) -> Optional[str]:
        return self._get('warm_image_id', None, False)

    @property
    def warm_sandbox_id(self) -> Optional[str]:
        return self._get('warm_sandbox_id', None, False)



@register
class SessionParticipant(Model):
    _fields = {'id': ('id', None, False), 'joined_at': ('joined_at', None, False), 'name': ('name', None, False), 'role': ('role', None, False)}

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def joined_at(self) -> Optional[str]:
        return self._get('joined_at', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def role(self) -> Optional[str]:
        return self._get('role', None, False)



@register
class SnapshotRecord(Model):
    _fields = {'created_at': ('created_at', None, False), 'name': ('name', None, False), 'names': ('names', None, False), 'project_id': ('project_id', None, False), 'snapshot_id': ('snapshot_id', None, False), 'source_sandbox_id': ('source_sandbox_id', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def names(self) -> Optional[List[str]]:
        return self._get('names', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def snapshot_id(self) -> Optional[str]:
        return self._get('snapshot_id', None, False)

    @property
    def source_sandbox_id(self) -> Optional[str]:
        return self._get('source_sandbox_id', None, False)



@register
class SpendSummary(Model):
    _fields = {'prepaid_credits_usd': ('prepaid_credits_usd', None, False), 'hard_cap_usd': ('hard_cap_usd', None, False), 'spent_usd': ('spent_usd', None, False), 'remaining_usd': ('remaining_usd', None, False), 'burn_rate_usd_per_hr': ('burn_rate_usd_per_hr', None, False), 'cap_triggered': ('cap_triggered', None, False), 'running_count': ('running_count', None, False), 'paused_count': ('paused_count', None, False)}

    @property
    def prepaid_credits_usd(self) -> Optional[float]:
        return self._get('prepaid_credits_usd', None, False)

    @property
    def hard_cap_usd(self) -> Optional[float]:
        return self._get('hard_cap_usd', None, False)

    @property
    def spent_usd(self) -> Optional[float]:
        return self._get('spent_usd', None, False)

    @property
    def remaining_usd(self) -> Optional[float]:
        return self._get('remaining_usd', None, False)

    @property
    def burn_rate_usd_per_hr(self) -> Optional[float]:
        return self._get('burn_rate_usd_per_hr', None, False)

    @property
    def cap_triggered(self) -> Optional[bool]:
        return self._get('cap_triggered', None, False)

    @property
    def running_count(self) -> Optional[int]:
        return self._get('running_count', None, False)

    @property
    def paused_count(self) -> Optional[int]:
        return self._get('paused_count', None, False)



@register
class SSHToken(Model):
    _fields = {'created_at': ('created_at', None, False), 'expires_at': ('expires_at', None, False), 'id': ('id', None, False), 'project_id': ('project_id', None, False), 'revoked': ('revoked', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def revoked(self) -> Optional[bool]:
        return self._get('revoked', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class SteeringMessage(Model):
    _fields = {'applied_at': ('applied_at', None, False), 'author': ('author', None, False), 'created_at': ('created_at', None, False), 'id': ('id', None, False), 'message': ('message', None, False), 'mode': ('mode', None, False), 'session_id': ('session_id', None, False), 'status': ('status', None, False)}

    @property
    def applied_at(self) -> Optional[str]:
        return self._get('applied_at', None, False)

    @property
    def author(self) -> Optional[str]:
        return self._get('author', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def message(self) -> Optional[str]:
        return self._get('message', None, False)

    @property
    def mode(self) -> Optional[str]:
        """steer | constraint | interrupt"""
        return self._get('mode', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)

    @property
    def status(self) -> Optional[str]:
        """queued | applied"""
        return self._get('status', None, False)



@register
class TaskQueueInfo(Model):
    _fields = {'active_workers': ('active_workers', None, False), 'autoscaler': ('autoscaler', 'AutoscalerInfo', False), 'callback_secret_enc': ('callback_secret_enc', None, False), 'callback_url': ('callback_url', None, False), 'code': ('code', None, False), 'completed_total': ('completed_total', None, False), 'created_at': ('created_at', None, False), 'dead_letter_count': ('dead_letter_count', None, False), 'desired_workers': ('desired_workers', None, False), 'entrypoint': ('entrypoint', None, False), 'env': ('env', None, False), 'failed_total': ('failed_total', None, False), 'has_callback_secret': ('has_callback_secret', None, False), 'id': ('id', None, False), 'max_retries': ('max_retries', None, False), 'name': ('name', None, False), 'peak_workers': ('peak_workers', None, False), 'pip': ('pip', None, False), 'project_id': ('project_id', None, False), 'queued_count': ('queued_count', None, False), 'running_count': ('running_count', None, False), 'slug': ('slug', None, False), 'template': ('template', None, False), 'timeout_sec': ('timeout_sec', None, False), 'updated_at': ('updated_at', None, False), 'warm_image_id': ('warm_image_id', None, False)}

    @property
    def active_workers(self) -> Optional[int]:
        return self._get('active_workers', None, False)

    @property
    def autoscaler(self) -> Optional["AutoscalerInfo"]:
        return self._get('autoscaler', "AutoscalerInfo", False)

    @property
    def callback_secret_enc(self) -> Optional[str]:
        return self._get('callback_secret_enc', None, False)

    @property
    def callback_url(self) -> Optional[str]:
        return self._get('callback_url', None, False)

    @property
    def code(self) -> Optional[str]:
        return self._get('code', None, False)

    @property
    def completed_total(self) -> Optional[int]:
        return self._get('completed_total', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def dead_letter_count(self) -> Optional[int]:
        return self._get('dead_letter_count', None, False)

    @property
    def desired_workers(self) -> Optional[int]:
        return self._get('desired_workers', None, False)

    @property
    def entrypoint(self) -> Optional[str]:
        return self._get('entrypoint', None, False)

    @property
    def env(self) -> Optional[Dict[str, str]]:
        return self._get('env', None, False)

    @property
    def failed_total(self) -> Optional[int]:
        return self._get('failed_total', None, False)

    @property
    def has_callback_secret(self) -> Optional[bool]:
        return self._get('has_callback_secret', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def max_retries(self) -> Optional[int]:
        return self._get('max_retries', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def peak_workers(self) -> Optional[int]:
        return self._get('peak_workers', None, False)

    @property
    def pip(self) -> Optional[List[str]]:
        return self._get('pip', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def queued_count(self) -> Optional[int]:
        return self._get('queued_count', None, False)

    @property
    def running_count(self) -> Optional[int]:
        return self._get('running_count', None, False)

    @property
    def slug(self) -> Optional[str]:
        return self._get('slug', None, False)

    @property
    def template(self) -> Optional[str]:
        return self._get('template', None, False)

    @property
    def timeout_sec(self) -> Optional[int]:
        return self._get('timeout_sec', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)

    @property
    def warm_image_id(self) -> Optional[str]:
        return self._get('warm_image_id', None, False)



@register
class TemplateCatalogItem(Model):
    _fields = {'built_in': ('built_in', None, False), 'category': ('category', None, False), 'default_timeout_sec': ('default_timeout_sec', None, False), 'description': ('description', None, False), 'disk_mb': ('disk_mb', None, False), 'id': ('id', None, False), 'memory_mb': ('memory_mb', None, False), 'name': ('name', None, False), 'tools': ('tools', None, False), 'vcpu': ('vcpu', None, False)}

    @property
    def built_in(self) -> Optional[bool]:
        return self._get('built_in', None, False)

    @property
    def category(self) -> Optional[str]:
        """general | code-interpreter | runtime | coding-agent | desktop | dind | playground | custom"""
        return self._get('category', None, False)

    @property
    def default_timeout_sec(self) -> Optional[int]:
        return self._get('default_timeout_sec', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def disk_mb(self) -> Optional[int]:
        return self._get('disk_mb', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def memory_mb(self) -> Optional[int]:
        return self._get('memory_mb', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def tools(self) -> Optional[List[str]]:
        return self._get('tools', None, False)

    @property
    def vcpu(self) -> Optional[int]:
        return self._get('vcpu', None, False)



@register
class VolumeRecord(Model):
    _fields = {'id': ('id', None, False), 'name': ('name', None, False), 'project_id': ('project_id', None, False), 'size_mb': ('size_mb', None, False), 'used_bytes': ('used_bytes', None, False), 'file_count': ('file_count', None, False), 'created_at': ('created_at', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def size_mb(self) -> Optional[int]:
        return self._get('size_mb', None, False)

    @property
    def used_bytes(self) -> Optional[int]:
        return self._get('used_bytes', None, False)

    @property
    def file_count(self) -> Optional[int]:
        return self._get('file_count', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class VolumeFileEntry(Model):
    _fields = {'is_dir': ('is_dir', None, False), 'mod_time': ('mod_time', None, False), 'path': ('path', None, False), 'size': ('size', None, False)}

    @property
    def is_dir(self) -> Optional[bool]:
        return self._get('is_dir', None, False)

    @property
    def mod_time(self) -> Optional[str]:
        return self._get('mod_time', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def size(self) -> Optional[int]:
        return self._get('size', None, False)



@register
class VolumeInfo(Model):
    _fields = {'created_at': ('created_at', None, False), 'file_count': ('file_count', None, False), 'id': ('id', None, False), 'name': ('name', None, False), 'project_id': ('project_id', None, False), 'size_mb': ('size_mb', None, False), 'updated_at': ('updated_at', None, False), 'used_bytes': ('used_bytes', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def file_count(self) -> Optional[int]:
        return self._get('file_count', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def size_mb(self) -> Optional[int]:
        return self._get('size_mb', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)

    @property
    def used_bytes(self) -> Optional[int]:
        return self._get('used_bytes', None, False)



@register
class WatchEvent(Model):
    _fields = {'type': ('type', None, False), 'path': ('path', None, False), 'error': ('error', None, False)}

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)



@register
class WebhookDelivery(Model):
    _fields = {'attempts': ('attempts', None, False), 'delivered_at': ('delivered_at', None, False), 'error': ('error', None, False), 'event': ('event', None, False), 'id': ('id', None, False), 'latency_ms': ('latency_ms', None, False), 'project_id': ('project_id', None, False), 'status_code': ('status_code', None, False), 'success': ('success', None, False), 'url': ('url', None, False), 'webhook_id': ('webhook_id', None, False)}

    @property
    def attempts(self) -> Optional[int]:
        return self._get('attempts', None, False)

    @property
    def delivered_at(self) -> Optional[str]:
        return self._get('delivered_at', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)

    @property
    def event(self) -> Optional[str]:
        return self._get('event', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def latency_ms(self) -> Optional[int]:
        return self._get('latency_ms', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def status_code(self) -> Optional[int]:
        return self._get('status_code', None, False)

    @property
    def success(self) -> Optional[bool]:
        return self._get('success', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def webhook_id(self) -> Optional[str]:
        return self._get('webhook_id', None, False)



@register
class WebhookEndpoint(Model):
    _fields = {'created_at': ('created_at', None, False), 'description': ('description', None, False), 'enabled': ('enabled', None, False), 'events': ('events', None, False), 'id': ('id', None, False), 'project_id': ('project_id', None, False), 'secret': ('secret', None, False), 'url': ('url', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def enabled(self) -> Optional[bool]:
        return self._get('enabled', None, False)

    @property
    def events(self) -> Optional[List[str]]:
        return self._get('events', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def secret(self) -> Optional[str]:
        return self._get('secret', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class WebhookEndpointInfo(Model):
    _fields = {'created_at': ('created_at', None, False), 'description': ('description', None, False), 'enabled': ('enabled', None, False), 'events': ('events', None, False), 'id': ('id', None, False), 'project_id': ('project_id', None, False), 'url': ('url', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def enabled(self) -> Optional[bool]:
        return self._get('enabled', None, False)

    @property
    def events(self) -> Optional[List[str]]:
        return self._get('events', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class WireGuardConfig(Model):
    _fields = {'allowed_ips': ('allowed_ips', None, False), 'client_wg_conf': ('client_wg_conf', None, False), 'listen_port': ('listen_port', None, False), 'peer_endpoint': ('peer_endpoint', None, False), 'peer_public_key': ('peer_public_key', None, False), 'server_public_key': ('server_public_key', None, False), 'tunnel_address': ('tunnel_address', None, False)}

    @property
    def allowed_ips(self) -> Optional[List[str]]:
        return self._get('allowed_ips', None, False)

    @property
    def client_wg_conf(self) -> Optional[str]:
        return self._get('client_wg_conf', None, False)

    @property
    def listen_port(self) -> Optional[int]:
        return self._get('listen_port', None, False)

    @property
    def peer_endpoint(self) -> Optional[str]:
        return self._get('peer_endpoint', None, False)

    @property
    def peer_public_key(self) -> Optional[str]:
        return self._get('peer_public_key', None, False)

    @property
    def server_public_key(self) -> Optional[str]:
        return self._get('server_public_key', None, False)

    @property
    def tunnel_address(self) -> Optional[str]:
        return self._get('tunnel_address', None, False)



@register
class WorkflowStepCheckpoint(Model):
    _fields = {'attempts': ('attempts', None, False), 'cached_replays': ('cached_replays', None, False), 'completed_at': ('completed_at', None, False), 'duration_ms': ('duration_ms', None, False), 'error': ('error', None, False), 'name': ('name', None, False), 'result': ('result', None, False), 'status': ('status', None, False), 'step_id': ('step_id', None, False)}

    @property
    def attempts(self) -> Optional[int]:
        return self._get('attempts', None, False)

    @property
    def cached_replays(self) -> Optional[int]:
        return self._get('cached_replays', None, False)

    @property
    def completed_at(self) -> Optional[str]:
        return self._get('completed_at', None, False)

    @property
    def duration_ms(self) -> Optional[int]:
        return self._get('duration_ms', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def result(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('result', None, False)

    @property
    def status(self) -> Optional[str]:
        """completed | failed"""
        return self._get('status', None, False)

    @property
    def step_id(self) -> Optional[str]:
        return self._get('step_id', None, False)



@register
class WorkflowRun(Model):
    _fields = {'args': ('args', None, False), 'attempts': ('attempts', None, False), 'completed_at': ('completed_at', None, False), 'created_at': ('created_at', None, False), 'error': ('error', None, False), 'events': ('events', None, False), 'id': ('id', None, False), 'idempotency_key': ('idempotency_key', None, False), 'kwargs': ('kwargs', None, False), 'max_retries': ('max_retries', None, False), 'output': ('output', None, False), 'project_id': ('project_id', None, False), 'replayed_steps': ('replayed_steps', None, False), 'sandbox_id': ('sandbox_id', None, False), 'sleep_timer_key': ('sleep_timer_key', None, False), 'sleep_until': ('sleep_until', None, False), 'status': ('status', None, False), 'stderr': ('stderr', None, False), 'stdout': ('stdout', None, False), 'step_order': ('step_order', None, False), 'steps': ('steps', None, False), 'updated_at': ('updated_at', None, False), 'waiting_event': ('waiting_event', None, False), 'workflow_id': ('workflow_id', None, False), 'workflow_slug': ('workflow_slug', None, False)}

    @property
    def args(self) -> Optional[List[Any]]:
        return self._get('args', None, False)

    @property
    def attempts(self) -> Optional[int]:
        return self._get('attempts', None, False)

    @property
    def completed_at(self) -> Optional[str]:
        return self._get('completed_at', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)

    @property
    def events(self) -> Optional[Dict[str, Any]]:
        return self._get('events', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def idempotency_key(self) -> Optional[str]:
        return self._get('idempotency_key', None, False)

    @property
    def kwargs(self) -> Optional[Dict[str, Any]]:
        return self._get('kwargs', None, False)

    @property
    def max_retries(self) -> Optional[int]:
        return self._get('max_retries', None, False)

    @property
    def output(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('output', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def replayed_steps(self) -> Optional[int]:
        return self._get('replayed_steps', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def sleep_timer_key(self) -> Optional[str]:
        return self._get('sleep_timer_key', None, False)

    @property
    def sleep_until(self) -> Optional[str]:
        return self._get('sleep_until', None, False)

    @property
    def status(self) -> Optional[str]:
        """queued | running | sleeping | waiting_event | completed | failed | cancelled"""
        return self._get('status', None, False)

    @property
    def stderr(self) -> Optional[str]:
        return self._get('stderr', None, False)

    @property
    def stdout(self) -> Optional[str]:
        return self._get('stdout', None, False)

    @property
    def step_order(self) -> Optional[List[str]]:
        return self._get('step_order', None, False)

    @property
    def steps(self) -> Optional[Dict[str, "WorkflowStepCheckpoint"]]:
        return self._get('steps', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)

    @property
    def waiting_event(self) -> Optional[str]:
        return self._get('waiting_event', None, False)

    @property
    def workflow_id(self) -> Optional[str]:
        return self._get('workflow_id', None, False)

    @property
    def workflow_slug(self) -> Optional[str]:
        return self._get('workflow_slug', None, False)



@register
class WorkspaceProxy(Model):
    _fields = {'allowed_cidrs': ('allowed_cidrs', None, False), 'created_at': ('created_at', None, False), 'id': ('id', None, False), 'name': ('name', None, False), 'project_id': ('project_id', None, False), 'static_egress_ip': ('static_egress_ip', None, False), 'upstream_proxy_url': ('upstream_proxy_url', None, False), 'wg_private_key_enc': ('wg_private_key_enc', None, False), 'wireguard': ('wireguard', 'WireGuardConfig', False)}

    @property
    def allowed_cidrs(self) -> Optional[List[str]]:
        return self._get('allowed_cidrs', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def static_egress_ip(self) -> Optional[str]:
        return self._get('static_egress_ip', None, False)

    @property
    def upstream_proxy_url(self) -> Optional[str]:
        return self._get('upstream_proxy_url', None, False)

    @property
    def wg_private_key_enc(self) -> Optional[str]:
        """encrypted at rest"""
        return self._get('wg_private_key_enc', None, False)

    @property
    def wireguard(self) -> Optional["WireGuardConfig"]:
        return self._get('wireguard', "WireGuardConfig", False)



@register
class GetAccountResponseLimits(Model):
    _fields = {'max_batch_inputs': ('max_batch_inputs', None, False), 'max_concurrent_sandboxes': ('max_concurrent_sandboxes', None, False), 'max_creates_per_minute': ('max_creates_per_minute', None, False), 'max_sandbox_lifetime_seconds': ('max_sandbox_lifetime_seconds', None, False)}

    @property
    def max_batch_inputs(self) -> Optional[int]:
        return self._get('max_batch_inputs', None, False)

    @property
    def max_concurrent_sandboxes(self) -> Optional[int]:
        return self._get('max_concurrent_sandboxes', None, False)

    @property
    def max_creates_per_minute(self) -> Optional[int]:
        return self._get('max_creates_per_minute', None, False)

    @property
    def max_sandbox_lifetime_seconds(self) -> Optional[int]:
        return self._get('max_sandbox_lifetime_seconds', None, False)



@register
class GetAccountResponsePricing(Model):
    _fields = {'currency': ('currency', None, False), 'eur_sepa_invoicing': ('eur_sepa_invoicing', None, False), 'usd_per_backup_storage_gib_hour': ('usd_per_backup_storage_gib_hour', None, False), 'usd_per_gib_hour': ('usd_per_gib_hour', None, False), 'usd_per_paused_storage_gib_hour': ('usd_per_paused_storage_gib_hour', None, False), 'usd_per_vcpu_hour': ('usd_per_vcpu_hour', None, False)}

    @property
    def currency(self) -> Optional[str]:
        return self._get('currency', None, False)

    @property
    def eur_sepa_invoicing(self) -> Optional[bool]:
        return self._get('eur_sepa_invoicing', None, False)

    @property
    def usd_per_backup_storage_gib_hour(self) -> Optional[float]:
        return self._get('usd_per_backup_storage_gib_hour', None, False)

    @property
    def usd_per_gib_hour(self) -> Optional[float]:
        return self._get('usd_per_gib_hour', None, False)

    @property
    def usd_per_paused_storage_gib_hour(self) -> Optional[float]:
        return self._get('usd_per_paused_storage_gib_hour', None, False)

    @property
    def usd_per_vcpu_hour(self) -> Optional[float]:
        return self._get('usd_per_vcpu_hour', None, False)



@register
class GetAccountResponseRunning(Model):
    _fields = {'paused': ('paused', None, False), 'sandboxes': ('sandboxes', None, False)}

    @property
    def paused(self) -> Optional[int]:
        return self._get('paused', None, False)

    @property
    def sandboxes(self) -> Optional[int]:
        return self._get('sandboxes', None, False)



@register
class GetAccountResponseSpend(Model):
    _fields = {'backup_storage_bytes': ('backup_storage_bytes', None, False), 'backup_storage_cost_usd': ('backup_storage_cost_usd', None, False), 'burn_rate_usd_h': ('burn_rate_usd_h', None, False), 'cap_triggered': ('cap_triggered', None, False), 'limit_cents': ('limit_cents', None, False), 'limit_usd': ('limit_usd', None, False), 'paused_storage_cost_usd': ('paused_storage_cost_usd', None, False), 'remaining_usd': ('remaining_usd', None, False), 'unlimited': ('unlimited', None, False), 'used_cents': ('used_cents', None, False), 'used_usd': ('used_usd', None, False)}

    @property
    def backup_storage_bytes(self) -> Optional[int]:
        return self._get('backup_storage_bytes', None, False)

    @property
    def backup_storage_cost_usd(self) -> Optional[float]:
        return self._get('backup_storage_cost_usd', None, False)

    @property
    def burn_rate_usd_h(self) -> Optional[float]:
        return self._get('burn_rate_usd_h', None, False)

    @property
    def cap_triggered(self) -> Optional[bool]:
        return self._get('cap_triggered', None, False)

    @property
    def limit_cents(self) -> Optional[float]:
        return self._get('limit_cents', None, False)

    @property
    def limit_usd(self) -> Optional[float]:
        return self._get('limit_usd', None, False)

    @property
    def paused_storage_cost_usd(self) -> Optional[float]:
        return self._get('paused_storage_cost_usd', None, False)

    @property
    def remaining_usd(self) -> Optional[float]:
        return self._get('remaining_usd', None, False)

    @property
    def unlimited(self) -> Optional[bool]:
        return self._get('unlimited', None, False)

    @property
    def used_cents(self) -> Optional[float]:
        return self._get('used_cents', None, False)

    @property
    def used_usd(self) -> Optional[float]:
        return self._get('used_usd', None, False)



@register
class GetAccountResponse(Model):
    _fields = {'access': ('access', None, False), 'key_id': ('key_id', None, False), 'limits': ('limits', 'GetAccountResponseLimits', False), 'pricing': ('pricing', 'GetAccountResponsePricing', False), 'project_id': ('project_id', None, False), 'regions': ('regions', 'RegionStatus', True), 'role': ('role', None, False), 'running': ('running', 'GetAccountResponseRunning', False), 'scopes': ('scopes', None, False), 'spend': ('spend', 'GetAccountResponseSpend', False), 'suspended': ('suspended', None, False)}

    @property
    def access(self) -> Optional[str]:
        return self._get('access', None, False)

    @property
    def key_id(self) -> Optional[str]:
        return self._get('key_id', None, False)

    @property
    def limits(self) -> Optional["GetAccountResponseLimits"]:
        return self._get('limits', "GetAccountResponseLimits", False)

    @property
    def pricing(self) -> Optional["GetAccountResponsePricing"]:
        return self._get('pricing', "GetAccountResponsePricing", False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def regions(self) -> Optional[List["RegionStatus"]]:
        return self._get('regions', "RegionStatus", True)

    @property
    def role(self) -> Optional[str]:
        return self._get('role', None, False)

    @property
    def running(self) -> Optional["GetAccountResponseRunning"]:
        return self._get('running', "GetAccountResponseRunning", False)

    @property
    def scopes(self) -> Optional[List[str]]:
        return self._get('scopes', None, False)

    @property
    def spend(self) -> Optional["GetAccountResponseSpend"]:
        return self._get('spend', "GetAccountResponseSpend", False)

    @property
    def suspended(self) -> Optional[bool]:
        return self._get('suspended', None, False)



@register
class GetAccountUsageResponseCompute(Model):
    _fields = {'cost_usd': ('cost_usd', None, False), 'running_seconds': ('running_seconds', None, False), 'sandboxes': ('sandboxes', None, False)}

    @property
    def cost_usd(self) -> Optional[float]:
        return self._get('cost_usd', None, False)

    @property
    def running_seconds(self) -> Optional[float]:
        return self._get('running_seconds', None, False)

    @property
    def sandboxes(self) -> Optional[int]:
        return self._get('sandboxes', None, False)



@register
class GetAccountUsageResponse(Model):
    _fields = {'compute': ('compute', 'GetAccountUsageResponseCompute', False), 'currency': ('currency', None, False), 'from': ('from_', None, False), 'project_id': ('project_id', None, False), 'to': ('to', None, False), 'total_cents': ('total_cents', None, False), 'total_usd': ('total_usd', None, False)}

    @property
    def compute(self) -> Optional["GetAccountUsageResponseCompute"]:
        return self._get('compute', "GetAccountUsageResponseCompute", False)

    @property
    def currency(self) -> Optional[str]:
        return self._get('currency', None, False)

    @property
    def from_(self) -> Optional[str]:
        return self._get('from', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def to(self) -> Optional[str]:
        return self._get('to', None, False)

    @property
    def total_cents(self) -> Optional[float]:
        return self._get('total_cents', None, False)

    @property
    def total_usd(self) -> Optional[float]:
        return self._get('total_usd', None, False)



@register
class ListApprovalsResponse(Model):
    _fields = {'approvals': ('approvals', None, False)}

    @property
    def approvals(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('approvals', None, False)



@register
class ListArchivesResponse(Model):
    _fields = {'archives': ('archives', 'SandboxArchive', True)}

    @property
    def archives(self) -> Optional[List["SandboxArchive"]]:
        return self._get('archives', "SandboxArchive", True)



@register
class DeleteArchiveResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class RestoreArchiveResponse(Model):
    _fields = {'bytes': ('bytes', None, False), 'restored_from': ('restored_from', None, False), 'sandbox_id': ('sandbox_id', None, False), 'template_id': ('template_id', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def bytes(self) -> Optional[int]:
        return self._get('bytes', None, False)

    @property
    def restored_from(self) -> Optional[str]:
        return self._get('restored_from', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class AuditExportResponse(Model):
    _fields = {'checkpoint': ('checkpoint', 'BrokerAuditCheckpoint', False), 'events': ('events', 'BrokerAuditEvent', True)}

    @property
    def checkpoint(self) -> Optional["BrokerAuditCheckpoint"]:
        return self._get('checkpoint', "BrokerAuditCheckpoint", False)

    @property
    def events(self) -> Optional[List["BrokerAuditEvent"]]:
        return self._get('events', "BrokerAuditEvent", True)



@register
class AuditQueryResponse(Model):
    _fields = {'backend': ('backend', None, False), 'count': ('count', None, False), 'events': ('events', 'BrokerAuditChRow', True)}

    @property
    def backend(self) -> Optional[str]:
        return self._get('backend', None, False)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def events(self) -> Optional[List["BrokerAuditChRow"]]:
        return self._get('events', "BrokerAuditChRow", True)



@register
class ListBatchResponse(Model):
    _fields = {'jobs': ('jobs', 'BatchJob', True)}

    @property
    def jobs(self) -> Optional[List["BatchJob"]]:
        return self._get('jobs', "BatchJob", True)



@register
class CancelBatchResponse(Model):
    _fields = {'id': ('id', None, False), 'status': ('status', None, False)}

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)



@register
class GetBatchResultsResponse(Model):
    _fields = {'id': ('id', None, False), 'results': ('results', None, False), 'status': ('status', None, False)}

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def results(self) -> Optional[List[Any]]:
        return self._get('results', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)



@register
class GetInvoiceResponseLineItems(Model):
    _fields = {'amount_usd': ('amount_usd', None, False), 'description': ('description', None, False), 'unit_rate': ('unit_rate', None, False)}

    @property
    def amount_usd(self) -> Optional[float]:
        return self._get('amount_usd', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def unit_rate(self) -> Optional[str]:
        return self._get('unit_rate', None, False)



@register
class GetInvoiceResponse(Model):
    _fields = {'billing_track': ('billing_track', None, False), 'currency': ('currency', None, False), 'fx_usd_to_eur': ('fx_usd_to_eur', None, False), 'invoice_number': ('invoice_number', None, False), 'issued_at': ('issued_at', None, False), 'line_items': ('line_items', 'GetInvoiceResponseLineItems', True), 'metered_usd': ('metered_usd', None, False), 'payment_method': ('payment_method', None, False), 'prepaid_credit_usd': ('prepaid_credit_usd', None, False), 'project_id': ('project_id', None, False), 'subtotal_eur': ('subtotal_eur', None, False), 'total_due_eur': ('total_due_eur', None, False), 'vat_eur': ('vat_eur', None, False), 'vat_rate': ('vat_rate', None, False)}

    @property
    def billing_track(self) -> Optional[str]:
        return self._get('billing_track', None, False)

    @property
    def currency(self) -> Optional[str]:
        return self._get('currency', None, False)

    @property
    def fx_usd_to_eur(self) -> Optional[float]:
        return self._get('fx_usd_to_eur', None, False)

    @property
    def invoice_number(self) -> Optional[str]:
        return self._get('invoice_number', None, False)

    @property
    def issued_at(self) -> Optional[str]:
        return self._get('issued_at', None, False)

    @property
    def line_items(self) -> Optional[List["GetInvoiceResponseLineItems"]]:
        return self._get('line_items', "GetInvoiceResponseLineItems", True)

    @property
    def metered_usd(self) -> Optional[float]:
        return self._get('metered_usd', None, False)

    @property
    def payment_method(self) -> Optional[str]:
        return self._get('payment_method', None, False)

    @property
    def prepaid_credit_usd(self) -> Optional[float]:
        return self._get('prepaid_credit_usd', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def subtotal_eur(self) -> Optional[str]:
        return self._get('subtotal_eur', None, False)

    @property
    def total_due_eur(self) -> Optional[str]:
        return self._get('total_due_eur', None, False)

    @property
    def vat_eur(self) -> Optional[str]:
        return self._get('vat_eur', None, False)

    @property
    def vat_rate(self) -> Optional[float]:
        return self._get('vat_rate', None, False)



@register
class GetPerSandboxBillingResponse(Model):
    _fields = {'count': ('count', None, False), 'cpu_seconds': ('cpu_seconds', None, False), 'disk_gb_seconds': ('disk_gb_seconds', None, False), 'ram_gb_seconds': ('ram_gb_seconds', None, False), 'sandboxes': ('sandboxes', 'SandboxSpendingRow', True), 'total_cost_usd': ('total_cost_usd', None, False)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def cpu_seconds(self) -> Optional[float]:
        return self._get('cpu_seconds', None, False)

    @property
    def disk_gb_seconds(self) -> Optional[float]:
        return self._get('disk_gb_seconds', None, False)

    @property
    def ram_gb_seconds(self) -> Optional[float]:
        return self._get('ram_gb_seconds', None, False)

    @property
    def sandboxes(self) -> Optional[List["SandboxSpendingRow"]]:
        return self._get('sandboxes', "SandboxSpendingRow", True)

    @property
    def total_cost_usd(self) -> Optional[float]:
        return self._get('total_cost_usd', None, False)



@register
class ListCertificatesResponse(Model):
    _fields = {'certificates': ('certificates', 'TLSCertificate', True), 'count': ('count', None, False)}

    @property
    def certificates(self) -> Optional[List["TLSCertificate"]]:
        return self._get('certificates', "TLSCertificate", True)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)



@register
class CreateCertificateResponse(Model):
    _fields = {'certificate': ('certificate', 'TLSCertificate', False)}

    @property
    def certificate(self) -> Optional["TLSCertificate"]:
        return self._get('certificate', "TLSCertificate", False)



@register
class DeleteCertificateResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class DeleteCheckpointResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class ListComputeTiersResponseLimits(Model):
    _fields = {'max_cpu': ('max_cpu', None, False), 'max_disk_mb': ('max_disk_mb', None, False), 'max_memory_mb': ('max_memory_mb', None, False), 'min_cpu': ('min_cpu', None, False), 'min_disk_mb': ('min_disk_mb', None, False), 'min_memory_mb': ('min_memory_mb', None, False)}

    @property
    def max_cpu(self) -> Optional[int]:
        return self._get('max_cpu', None, False)

    @property
    def max_disk_mb(self) -> Optional[int]:
        return self._get('max_disk_mb', None, False)

    @property
    def max_memory_mb(self) -> Optional[int]:
        return self._get('max_memory_mb', None, False)

    @property
    def min_cpu(self) -> Optional[int]:
        return self._get('min_cpu', None, False)

    @property
    def min_disk_mb(self) -> Optional[int]:
        return self._get('min_disk_mb', None, False)

    @property
    def min_memory_mb(self) -> Optional[int]:
        return self._get('min_memory_mb', None, False)



@register
class ListComputeTiersResponsePricing(Model):
    _fields = {'disk_gib_per_hour_usd': ('disk_gib_per_hour_usd', None, False), 'paused_compute_usd': ('paused_compute_usd', None, False), 'ram_gib_per_hour_usd': ('ram_gib_per_hour_usd', None, False), 'vcpu_per_hour_usd': ('vcpu_per_hour_usd', None, False)}

    @property
    def disk_gib_per_hour_usd(self) -> Optional[float]:
        return self._get('disk_gib_per_hour_usd', None, False)

    @property
    def paused_compute_usd(self) -> Optional[float]:
        return self._get('paused_compute_usd', None, False)

    @property
    def ram_gib_per_hour_usd(self) -> Optional[float]:
        return self._get('ram_gib_per_hour_usd', None, False)

    @property
    def vcpu_per_hour_usd(self) -> Optional[float]:
        return self._get('vcpu_per_hour_usd', None, False)



@register
class ListComputeTiersResponse(Model):
    _fields = {'cached_shapes': ('cached_shapes', None, False), 'limits': ('limits', 'ListComputeTiersResponseLimits', False), 'pricing': ('pricing', 'ListComputeTiersResponsePricing', False), 'tiers': ('tiers', 'ComputeTierSpec', True)}

    @property
    def cached_shapes(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('cached_shapes', None, False)

    @property
    def limits(self) -> Optional["ListComputeTiersResponseLimits"]:
        return self._get('limits', "ListComputeTiersResponseLimits", False)

    @property
    def pricing(self) -> Optional["ListComputeTiersResponsePricing"]:
        return self._get('pricing', "ListComputeTiersResponsePricing", False)

    @property
    def tiers(self) -> Optional[List["ComputeTierSpec"]]:
        return self._get('tiers', "ComputeTierSpec", True)



@register
class ListCronsResponse(Model):
    _fields = {'crons': ('crons', 'CronJob', True)}

    @property
    def crons(self) -> Optional[List["CronJob"]]:
        return self._get('crons', "CronJob", True)



@register
class DeleteCronResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class ListCronRunsResponse(Model):
    _fields = {'cron_id': ('cron_id', None, False), 'runs': ('runs', 'CronRun', True)}

    @property
    def cron_id(self) -> Optional[str]:
        return self._get('cron_id', None, False)

    @property
    def runs(self) -> Optional[List["CronRun"]]:
        return self._get('runs', "CronRun", True)



@register
class CreateDictResponse(Model):
    _fields = {'created_at': ('created_at', None, False), 'name': ('name', None, False), 'project_id': ('project_id', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)



@register
class ListDictsResponse(Model):
    _fields = {'dicts': ('dicts', None, False)}

    @property
    def dicts(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('dicts', None, False)



@register
class DeleteDictResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'name': ('name', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)



@register
class DictListItemsResponse(Model):
    _fields = {'items': ('items_', None, False), 'keys': ('keys_', None, False), 'len': ('len', None, False), 'name': ('name', None, False)}

    @property
    def items_(self) -> Optional[Dict[str, Any]]:
        return self._get('items', None, False)

    @property
    def keys_(self) -> Optional[List[str]]:
        return self._get('keys', None, False)

    @property
    def len(self) -> Optional[int]:
        return self._get('len', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)



@register
class DictPutItemResponse(Model):
    _fields = {'expires_at': ('expires_at', None, False), 'key': ('key', None, False), 'name': ('name', None, False), 'value': ('value', None, False)}

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def key(self) -> Optional[str]:
        return self._get('key', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def value(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('value', None, False)



@register
class DictGetItemResponse(Model):
    _fields = {'expires_at': ('expires_at', None, False), 'key': ('key', None, False), 'name': ('name', None, False), 'updated_at': ('updated_at', None, False), 'value': ('value', None, False)}

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def key(self) -> Optional[str]:
        return self._get('key', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)

    @property
    def value(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('value', None, False)



@register
class DictDeleteItemResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'key': ('key', None, False), 'name': ('name', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def key(self) -> Optional[str]:
        return self._get('key', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)



@register
class ListCustomDomainsResponse(Model):
    _fields = {'count': ('count', None, False), 'domains': ('domains', 'CustomDomainRecord', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def domains(self) -> Optional[List["CustomDomainRecord"]]:
        return self._get('domains', "CustomDomainRecord", True)



@register
class DeleteCustomDomainResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'domain': ('domain', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def domain(self) -> Optional[str]:
        return self._get('domain', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class ListExitSnapshotsResponse(Model):
    _fields = {'exit_snapshots': ('exit_snapshots', 'ExitSnapshotRecord', True)}

    @property
    def exit_snapshots(self) -> Optional[List["ExitSnapshotRecord"]]:
        return self._get('exit_snapshots', "ExitSnapshotRecord", True)



@register
class DeleteExitSnapshotResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class SignedFileTransferPutResponse(Model):
    _fields = {'bytes': ('bytes', None, False), 'path': ('path', None, False)}

    @property
    def bytes(self) -> Optional[int]:
        return self._get('bytes', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)



@register
class ListFunctionsResponse(Model):
    _fields = {'functions': ('functions', 'ServerlessFunction', True)}

    @property
    def functions(self) -> Optional[List["ServerlessFunction"]]:
        return self._get('functions', "ServerlessFunction", True)



@register
class DeleteFunctionResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class InvokeFunctionResponse(Model):
    _fields = {'cold_start': ('cold_start', None, False), 'duration_ms': ('duration_ms', None, False), 'function_id': ('function_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'slug': ('slug', None, False)}

    @property
    def cold_start(self) -> Optional[bool]:
        return self._get('cold_start', None, False)

    @property
    def duration_ms(self) -> Optional[int]:
        return self._get('duration_ms', None, False)

    @property
    def function_id(self) -> Optional[str]:
        return self._get('function_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def slug(self) -> Optional[str]:
        return self._get('slug', None, False)



@register
class ListImagesResponse(Model):
    _fields = {'images': ('images', 'BuiltImage', True)}

    @property
    def images(self) -> Optional[List["BuiltImage"]]:
        return self._get('images', "BuiltImage", True)



@register
class BuildImageResponse(Model):
    _fields = {'cached': ('cached', None, False), 'image': ('image', 'BuiltImage', False)}

    @property
    def cached(self) -> Optional[bool]:
        return self._get('cached', None, False)

    @property
    def image(self) -> Optional["BuiltImage"]:
        return self._get('image', "BuiltImage", False)



@register
class FromRegistryImageResponse(Model):
    _fields = {'cached': ('cached', None, False), 'image': ('image', 'BuiltImage', False)}

    @property
    def cached(self) -> Optional[bool]:
        return self._get('cached', None, False)

    @property
    def image(self) -> Optional["BuiltImage"]:
        return self._get('image', "BuiltImage", False)



@register
class ClaudeManagedAgentsConfigResponse(Model):
    _fields = {'allowed_domains': ('allowed_domains', None, False), 'api_url': ('api_url', None, False), 'concurrency': ('concurrency', None, False), 'exit_snapshot': ('exit_snapshot', None, False), 'integration': ('integration', None, False), 'security_notes': ('security_notes', None, False), 'spawn_sh': ('spawn_sh', None, False), 'systemd_unit': ('systemd_unit', None, False), 'template': ('template', None, False)}

    @property
    def allowed_domains(self) -> Optional[List[str]]:
        return self._get('allowed_domains', None, False)

    @property
    def api_url(self) -> Optional[str]:
        return self._get('api_url', None, False)

    @property
    def concurrency(self) -> Optional[int]:
        return self._get('concurrency', None, False)

    @property
    def exit_snapshot(self) -> Optional[bool]:
        return self._get('exit_snapshot', None, False)

    @property
    def integration(self) -> Optional[str]:
        return self._get('integration', None, False)

    @property
    def security_notes(self) -> Optional[List[str]]:
        return self._get('security_notes', None, False)

    @property
    def spawn_sh(self) -> Optional[str]:
        return self._get('spawn_sh', None, False)

    @property
    def systemd_unit(self) -> Optional[str]:
        return self._get('systemd_unit', None, False)

    @property
    def template(self) -> Optional[str]:
        return self._get('template', None, False)



@register
class ComposioMCPResponseError(Model):
    _fields = {'code': ('code', None, False), 'message': ('message', None, False)}

    @property
    def code(self) -> Optional[int]:
        return self._get('code', None, False)

    @property
    def message(self) -> Optional[str]:
        return self._get('message', None, False)



@register
class ComposioMCPResponseResultCapabilities(Model):
    _fields = {'tools': ('tools', None, False)}

    @property
    def tools(self) -> Optional[Dict[str, Any]]:
        return self._get('tools', None, False)



@register
class ComposioMCPResponseResultContent(Model):
    _fields = {'text': ('text', None, False), 'type': ('type', None, False)}

    @property
    def text(self) -> Optional[str]:
        return self._get('text', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class ComposioMCPResponseResultServerInfo(Model):
    _fields = {'name': ('name', None, False), 'version': ('version', None, False)}

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def version(self) -> Optional[str]:
        return self._get('version', None, False)



@register
class ComposioMCPResponseResult(Model):
    _fields = {'capabilities': ('capabilities', 'ComposioMCPResponseResultCapabilities', False), 'content': ('content', 'ComposioMCPResponseResultContent', True), 'entity_id': ('entity_id', None, False), 'isError': ('is_error', None, False), 'protocolVersion': ('protocol_version', None, False), 'serverInfo': ('server_info', 'ComposioMCPResponseResultServerInfo', False), 'tools': ('tools', None, False)}

    @property
    def capabilities(self) -> Optional["ComposioMCPResponseResultCapabilities"]:
        return self._get('capabilities', "ComposioMCPResponseResultCapabilities", False)

    @property
    def content(self) -> Optional[List["ComposioMCPResponseResultContent"]]:
        return self._get('content', "ComposioMCPResponseResultContent", True)

    @property
    def entity_id(self) -> Optional[str]:
        return self._get('entity_id', None, False)

    @property
    def is_error(self) -> Optional[bool]:
        return self._get('isError', None, False)

    @property
    def protocol_version(self) -> Optional[str]:
        return self._get('protocolVersion', None, False)

    @property
    def server_info(self) -> Optional["ComposioMCPResponseResultServerInfo"]:
        return self._get('serverInfo', "ComposioMCPResponseResultServerInfo", False)

    @property
    def tools(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('tools', None, False)



@register
class ComposioMCPResponse(Model):
    _fields = {'error': ('error', 'ComposioMCPResponseError', False), 'id': ('id', None, False), 'jsonrpc': ('jsonrpc', None, False), 'result': ('result', 'ComposioMCPResponseResult', False)}

    @property
    def error(self) -> Optional["ComposioMCPResponseError"]:
        return self._get('error', "ComposioMCPResponseError", False)

    @property
    def id(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('id', None, False)

    @property
    def jsonrpc(self) -> Optional[str]:
        return self._get('jsonrpc', None, False)

    @property
    def result(self) -> Optional["ComposioMCPResponseResult"]:
        return self._get('result', "ComposioMCPResponseResult", False)



@register
class ManagedToolsMCPResponseError(Model):
    _fields = {'code': ('code', None, False), 'message': ('message', None, False)}

    @property
    def code(self) -> Optional[int]:
        return self._get('code', None, False)

    @property
    def message(self) -> Optional[str]:
        return self._get('message', None, False)



@register
class ManagedToolsMCPResponseResultCapabilities(Model):
    _fields = {'tools': ('tools', None, False)}

    @property
    def tools(self) -> Optional[Dict[str, Any]]:
        return self._get('tools', None, False)



@register
class ManagedToolsMCPResponseResultContent(Model):
    _fields = {'text': ('text', None, False), 'type': ('type', None, False)}

    @property
    def text(self) -> Optional[str]:
        return self._get('text', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class ManagedToolsMCPResponseResultServerInfo(Model):
    _fields = {'name': ('name', None, False), 'version': ('version', None, False)}

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def version(self) -> Optional[str]:
        return self._get('version', None, False)



@register
class ManagedToolsMCPResponseResult(Model):
    _fields = {'capabilities': ('capabilities', 'ManagedToolsMCPResponseResultCapabilities', False), 'content': ('content', 'ManagedToolsMCPResponseResultContent', True), 'entity_id': ('entity_id', None, False), 'isError': ('is_error', None, False), 'protocolVersion': ('protocol_version', None, False), 'serverInfo': ('server_info', 'ManagedToolsMCPResponseResultServerInfo', False), 'tools': ('tools', None, False)}

    @property
    def capabilities(self) -> Optional["ManagedToolsMCPResponseResultCapabilities"]:
        return self._get('capabilities', "ManagedToolsMCPResponseResultCapabilities", False)

    @property
    def content(self) -> Optional[List["ManagedToolsMCPResponseResultContent"]]:
        return self._get('content', "ManagedToolsMCPResponseResultContent", True)

    @property
    def entity_id(self) -> Optional[str]:
        return self._get('entity_id', None, False)

    @property
    def is_error(self) -> Optional[bool]:
        return self._get('isError', None, False)

    @property
    def protocol_version(self) -> Optional[str]:
        return self._get('protocolVersion', None, False)

    @property
    def server_info(self) -> Optional["ManagedToolsMCPResponseResultServerInfo"]:
        return self._get('serverInfo', "ManagedToolsMCPResponseResultServerInfo", False)

    @property
    def tools(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('tools', None, False)



@register
class ManagedToolsMCPResponse(Model):
    _fields = {'error': ('error', 'ManagedToolsMCPResponseError', False), 'id': ('id', None, False), 'jsonrpc': ('jsonrpc', None, False), 'result': ('result', 'ManagedToolsMCPResponseResult', False)}

    @property
    def error(self) -> Optional["ManagedToolsMCPResponseError"]:
        return self._get('error', "ManagedToolsMCPResponseError", False)

    @property
    def id(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('id', None, False)

    @property
    def jsonrpc(self) -> Optional[str]:
        return self._get('jsonrpc', None, False)

    @property
    def result(self) -> Optional["ManagedToolsMCPResponseResult"]:
        return self._get('result', "ManagedToolsMCPResponseResult", False)



@register
class ListMeshPeersResponse(Model):
    _fields = {'caller_sandbox_id': ('caller_sandbox_id', None, False), 'count': ('count', None, False), 'dns_suffix': ('dns_suffix', None, False), 'peers': ('peers', None, False), 'project_id': ('project_id', None, False), 'subnet_cidr': ('subnet_cidr', None, False)}

    @property
    def caller_sandbox_id(self) -> Optional[str]:
        return self._get('caller_sandbox_id', None, False)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def dns_suffix(self) -> Optional[str]:
        return self._get('dns_suffix', None, False)

    @property
    def peers(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('peers', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def subnet_cidr(self) -> Optional[str]:
        return self._get('subnet_cidr', None, False)



@register
class MeshTCPConnectResponse(Model):
    _fields = {'connected': ('connected', None, False), 'latency_ms': ('latency_ms', None, False), 'port': ('port', None, False), 'raw': ('raw', None, False), 'target_hostname': ('target_hostname', None, False), 'target_ip': ('target_ip', None, False), 'target_sandbox_id': ('target_sandbox_id', None, False)}

    @property
    def connected(self) -> Optional[bool]:
        return self._get('connected', None, False)

    @property
    def latency_ms(self) -> Optional[int]:
        return self._get('latency_ms', None, False)

    @property
    def port(self) -> Optional[int]:
        return self._get('port', None, False)

    @property
    def raw(self) -> Optional[str]:
        return self._get('raw', None, False)

    @property
    def target_hostname(self) -> Optional[str]:
        return self._get('target_hostname', None, False)

    @property
    def target_ip(self) -> Optional[str]:
        return self._get('target_ip', None, False)

    @property
    def target_sandbox_id(self) -> Optional[str]:
        return self._get('target_sandbox_id', None, False)



@register
class ResolveMeshDNSResponse(Model):
    _fields = {'aliases': ('aliases', None, False), 'exposed_ports': ('exposed_ports', None, False), 'hostname': ('hostname', None, False), 'private_ip': ('private_ip', None, False), 'query': ('query', None, False), 'rcode': ('rcode', None, False), 'sandbox_id': ('sandbox_id', None, False), 'state': ('state', None, False), 'subnet_cidr': ('subnet_cidr', None, False), 'ttl': ('ttl', None, False)}

    @property
    def aliases(self) -> Optional[List[str]]:
        return self._get('aliases', None, False)

    @property
    def exposed_ports(self) -> Optional[List[int]]:
        return self._get('exposed_ports', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def private_ip(self) -> Optional[str]:
        return self._get('private_ip', None, False)

    @property
    def query(self) -> Optional[str]:
        return self._get('query', None, False)

    @property
    def rcode(self) -> Optional[str]:
        return self._get('rcode', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def state(self) -> Optional[str]:
        return self._get('state', None, False)

    @property
    def subnet_cidr(self) -> Optional[str]:
        return self._get('subnet_cidr', None, False)

    @property
    def ttl(self) -> Optional[int]:
        return self._get('ttl', None, False)



@register
class ListMeshPeersPeersResponse(Model):
    _fields = {'caller_sandbox_id': ('caller_sandbox_id', None, False), 'count': ('count', None, False), 'dns_suffix': ('dns_suffix', None, False), 'peers': ('peers', None, False), 'project_id': ('project_id', None, False), 'subnet_cidr': ('subnet_cidr', None, False)}

    @property
    def caller_sandbox_id(self) -> Optional[str]:
        return self._get('caller_sandbox_id', None, False)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def dns_suffix(self) -> Optional[str]:
        return self._get('dns_suffix', None, False)

    @property
    def peers(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('peers', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def subnet_cidr(self) -> Optional[str]:
        return self._get('subnet_cidr', None, False)



@register
class ListProxiesResponse(Model):
    _fields = {'proxies': ('proxies', 'WorkspaceProxy', True)}

    @property
    def proxies(self) -> Optional[List["WorkspaceProxy"]]:
        return self._get('proxies', "WorkspaceProxy", True)



@register
class DeleteProxyResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class CreateQueueResponse(Model):
    _fields = {'created_at': ('created_at', None, False), 'name': ('name', None, False), 'project_id': ('project_id', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)



@register
class ListQueuesResponse(Model):
    _fields = {'queues': ('queues', None, False)}

    @property
    def queues(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('queues', None, False)



@register
class DeleteQueueResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'name': ('name', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)



@register
class QueueGetResponse(Model):
    _fields = {'items': ('items_', None, False), 'name': ('name', None, False), 'partition': ('partition', None, False), 'remaining': ('remaining', None, False)}

    @property
    def items_(self) -> Optional[List[Any]]:
        return self._get('items', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def partition(self) -> Optional[str]:
        return self._get('partition', None, False)

    @property
    def remaining(self) -> Optional[int]:
        return self._get('remaining', None, False)



@register
class QueueLenResponse(Model):
    _fields = {'len': ('len', None, False), 'name': ('name', None, False), 'partition': ('partition', None, False)}

    @property
    def len(self) -> Optional[int]:
        return self._get('len', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def partition(self) -> Optional[str]:
        return self._get('partition', None, False)



@register
class QueuePutResponse(Model):
    _fields = {'depth': ('depth', None, False), 'enqueued': ('enqueued', None, False), 'name': ('name', None, False), 'partition': ('partition', None, False)}

    @property
    def depth(self) -> Optional[int]:
        return self._get('depth', None, False)

    @property
    def enqueued(self) -> Optional[int]:
        return self._get('enqueued', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def partition(self) -> Optional[str]:
        return self._get('partition', None, False)



@register
class ListRegionsResponse(Model):
    _fields = {'regions': ('regions', 'RegionStatus', True)}

    @property
    def regions(self) -> Optional[List["RegionStatus"]]:
        return self._get('regions', "RegionStatus", True)



@register
class ListRegistriesResponse(Model):
    _fields = {'count': ('count', None, False), 'registries': ('registries', 'ContainerRegistry', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def registries(self) -> Optional[List["ContainerRegistry"]]:
        return self._get('registries', "ContainerRegistry", True)



@register
class CreateRegistryResponse(Model):
    _fields = {'registry': ('registry', 'ContainerRegistry', False)}

    @property
    def registry(self) -> Optional["ContainerRegistry"]:
        return self._get('registry', "ContainerRegistry", False)



@register
class DeleteRegistryResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class DeleteSandboxResponseUsage(Model):
    _fields = {'cost_cents': ('cost_cents', None, False), 'cost_usd': ('cost_usd', None, False), 'cpu_count': ('cpu_count', None, False), 'memory_mb': ('memory_mb', None, False), 'running_seconds': ('running_seconds', None, False), 'template_id': ('template_id', None, False), 'uptime_ms': ('uptime_ms', None, False)}

    @property
    def cost_cents(self) -> Optional[float]:
        return self._get('cost_cents', None, False)

    @property
    def cost_usd(self) -> Optional[float]:
        return self._get('cost_usd', None, False)

    @property
    def cpu_count(self) -> Optional[int]:
        return self._get('cpu_count', None, False)

    @property
    def memory_mb(self) -> Optional[int]:
        return self._get('memory_mb', None, False)

    @property
    def running_seconds(self) -> Optional[float]:
        return self._get('running_seconds', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def uptime_ms(self) -> Optional[int]:
        return self._get('uptime_ms', None, False)



@register
class DeleteSandboxResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'exit_snapshot_id': ('exit_snapshot_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'usage': ('usage', 'DeleteSandboxResponseUsage', False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def exit_snapshot_id(self) -> Optional[str]:
        return self._get('exit_snapshot_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def usage(self) -> Optional["DeleteSandboxResponseUsage"]:
        return self._get('usage', "DeleteSandboxResponseUsage", False)



@register
class GetSandboxDetailsResponseResources(Model):
    _fields = {'cpu': ('cpu', None, False), 'disk_mb': ('disk_mb', None, False), 'memory_mb': ('memory_mb', None, False)}

    @property
    def cpu(self) -> Optional[int]:
        return self._get('cpu', None, False)

    @property
    def disk_mb(self) -> Optional[int]:
        return self._get('disk_mb', None, False)

    @property
    def memory_mb(self) -> Optional[int]:
        return self._get('memory_mb', None, False)



@register
class GetSandboxDetailsResponse(Model):
    _fields = {'active_backend': ('active_backend', None, False), 'cost_usd': ('cost_usd', None, False), 'env_keys': ('env_keys', None, False), 'lifecycle': ('lifecycle', 'LifecyclePolicy', False), 'metadata': ('metadata', None, False), 'name': ('name', None, False), 'network': ('network', 'SandboxNetworkRule', False), 'resources': ('resources', 'GetSandboxDetailsResponseResources', False), 'running_seconds': ('running_seconds', None, False), 'sandbox_id': ('sandbox_id', None, False), 'status': ('status', None, False), 'template_id': ('template_id', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def active_backend(self) -> Optional[str]:
        return self._get('active_backend', None, False)

    @property
    def cost_usd(self) -> Optional[float]:
        return self._get('cost_usd', None, False)

    @property
    def env_keys(self) -> Optional[List[str]]:
        return self._get('env_keys', None, False)

    @property
    def lifecycle(self) -> Optional["LifecyclePolicy"]:
        return self._get('lifecycle', "LifecyclePolicy", False)

    @property
    def metadata(self) -> Optional[Dict[str, str]]:
        return self._get('metadata', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def network(self) -> Optional["SandboxNetworkRule"]:
        return self._get('network', "SandboxNetworkRule", False)

    @property
    def resources(self) -> Optional["GetSandboxDetailsResponseResources"]:
        return self._get('resources', "GetSandboxDetailsResponseResources", False)

    @property
    def running_seconds(self) -> Optional[float]:
        return self._get('running_seconds', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class PatchSandboxResponse(Model):
    _fields = {'active_backend': ('active_backend', None, False), 'broker_patched': ('broker_patched', None, False), 'closed_conns': ('closed_conns', None, False), 'env_applied_live': ('env_applied_live', None, False), 'env_keys': ('env_keys', None, False), 'lifecycle': ('lifecycle', 'LifecyclePolicy', False), 'metadata': ('metadata', None, False), 'name': ('name', None, False), 'network': ('network', 'SandboxNetworkRule', False), 'sandbox_id': ('sandbox_id', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def active_backend(self) -> Optional[str]:
        return self._get('active_backend', None, False)

    @property
    def broker_patched(self) -> Optional[bool]:
        return self._get('broker_patched', None, False)

    @property
    def closed_conns(self) -> Optional[int]:
        return self._get('closed_conns', None, False)

    @property
    def env_applied_live(self) -> Optional[bool]:
        return self._get('env_applied_live', None, False)

    @property
    def env_keys(self) -> Optional[List[str]]:
        return self._get('env_keys', None, False)

    @property
    def lifecycle(self) -> Optional["LifecyclePolicy"]:
        return self._get('lifecycle', "LifecyclePolicy", False)

    @property
    def metadata(self) -> Optional[Dict[str, str]]:
        return self._get('metadata', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def network(self) -> Optional["SandboxNetworkRule"]:
        return self._get('network', "SandboxNetworkRule", False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class AgentHealthResponse(Model):
    _fields = {'channels': ('channels', None, False), 'harness': ('harness', None, False), 'sandbox_id': ('sandbox_id', None, False), 'status': ('status', None, False), 'version': ('version', None, False)}

    @property
    def channels(self) -> Optional[List[str]]:
        return self._get('channels', None, False)

    @property
    def harness(self) -> Optional[str]:
        return self._get('harness', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)

    @property
    def version(self) -> Optional[str]:
        return self._get('version', None, False)



@register
class AgentModelsResponse(Model):
    _fields = {'mode': ('mode', None, False), 'models': ('models', None, False), 'note': ('note', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def mode(self) -> Optional[str]:
        return self._get('mode', None, False)

    @property
    def models(self) -> Optional[List[Any]]:
        return self._get('models', None, False)

    @property
    def note(self) -> Optional[str]:
        return self._get('note', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class ListAgentSessionsResponse(Model):
    _fields = {'count': ('count', None, False), 'sandbox_id': ('sandbox_id', None, False), 'sessions': ('sessions', None, False)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def sessions(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('sessions', None, False)



@register
class DeleteAgentSessionResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class AgentSessionParticipantsResponse(Model):
    _fields = {'active_count': ('active_count', None, False), 'active_turn_id': ('active_turn_id', None, False), 'busy': ('busy', None, False), 'participants': ('participants', 'SessionParticipant', True), 'pending_steering': ('pending_steering', None, False), 'sandbox_id': ('sandbox_id', None, False), 'session_id': ('session_id', None, False)}

    @property
    def active_count(self) -> Optional[int]:
        return self._get('active_count', None, False)

    @property
    def active_turn_id(self) -> Optional[str]:
        return self._get('active_turn_id', None, False)

    @property
    def busy(self) -> Optional[bool]:
        return self._get('busy', None, False)

    @property
    def participants(self) -> Optional[List["SessionParticipant"]]:
        return self._get('participants', "SessionParticipant", True)

    @property
    def pending_steering(self) -> Optional[int]:
        return self._get('pending_steering', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)



@register
class SteerAgentSessionResponse(Model):
    _fields = {'in_flight': ('in_flight', None, False), 'output_text': ('output_text', None, False), 'sandbox_id': ('sandbox_id', None, False), 'session_id': ('session_id', None, False), 'steering': ('steering', 'SteeringMessage', False), 'stream_id': ('stream_id', None, False)}

    @property
    def in_flight(self) -> Optional[bool]:
        return self._get('in_flight', None, False)

    @property
    def output_text(self) -> Optional[str]:
        return self._get('output_text', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)

    @property
    def steering(self) -> Optional["SteeringMessage"]:
        return self._get('steering', "SteeringMessage", False)

    @property
    def stream_id(self) -> Optional[str]:
        return self._get('stream_id', None, False)



@register
class ListAgentSteeringResponse(Model):
    _fields = {'active_turn_id': ('active_turn_id', None, False), 'count': ('count', None, False), 'sandbox_id': ('sandbox_id', None, False), 'session_id': ('session_id', None, False), 'steering': ('steering', 'SteeringMessage', True)}

    @property
    def active_turn_id(self) -> Optional[str]:
        return self._get('active_turn_id', None, False)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)

    @property
    def steering(self) -> Optional[List["SteeringMessage"]]:
        return self._get('steering', "SteeringMessage", True)



@register
class AndroidADBResponse(Model):
    _fields = {'exit_code': ('exit_code', None, False), 'stdout': ('stdout', None, False)}

    @property
    def exit_code(self) -> Optional[int]:
        return self._get('exit_code', None, False)

    @property
    def stdout(self) -> Optional[str]:
        return self._get('stdout', None, False)



@register
class AndroidKeyResponse(Model):
    _fields = {'action': ('action', None, False), 'ok': ('ok', None, False), 'output': ('output', None, False)}

    @property
    def action(self) -> Optional[str]:
        return self._get('action', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def output(self) -> Optional[str]:
        return self._get('output', None, False)



@register
class AndroidScreenshotResponse(Model):
    _fields = {'base64': ('base64', None, False), 'height': ('height', None, False), 'mime_type': ('mime_type', None, False), 'sandbox_id': ('sandbox_id', None, False), 'size_bytes': ('size_bytes', None, False), 'width': ('width', None, False)}

    @property
    def base64(self) -> Optional[str]:
        return self._get('base64', None, False)

    @property
    def height(self) -> Optional[int]:
        return self._get('height', None, False)

    @property
    def mime_type(self) -> Optional[str]:
        return self._get('mime_type', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def size_bytes(self) -> Optional[int]:
        return self._get('size_bytes', None, False)

    @property
    def width(self) -> Optional[int]:
        return self._get('width', None, False)



@register
class AndroidStatusResponse(Model):
    _fields = {'android_release': ('android_release', None, False), 'boot_completed': ('boot_completed', None, False), 'dpi': ('dpi', None, False), 'image': ('image', None, False), 'last_error': ('last_error', None, False), 'resolution': ('resolution', None, False), 'sandbox_id': ('sandbox_id', None, False), 'screen_url': ('screen_url', None, False), 'status': ('status', None, False)}

    @property
    def android_release(self) -> Optional[str]:
        return self._get('android_release', None, False)

    @property
    def boot_completed(self) -> Optional[bool]:
        return self._get('boot_completed', None, False)

    @property
    def dpi(self) -> Optional[int]:
        return self._get('dpi', None, False)

    @property
    def image(self) -> Optional[str]:
        return self._get('image', None, False)

    @property
    def last_error(self) -> Optional[str]:
        return self._get('last_error', None, False)

    @property
    def resolution(self) -> Optional[str]:
        return self._get('resolution', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def screen_url(self) -> Optional[str]:
        return self._get('screen_url', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)



@register
class AndroidSwipeResponse(Model):
    _fields = {'action': ('action', None, False), 'ok': ('ok', None, False), 'output': ('output', None, False)}

    @property
    def action(self) -> Optional[str]:
        return self._get('action', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def output(self) -> Optional[str]:
        return self._get('output', None, False)



@register
class AndroidTapResponse(Model):
    _fields = {'action': ('action', None, False), 'ok': ('ok', None, False), 'output': ('output', None, False)}

    @property
    def action(self) -> Optional[str]:
        return self._get('action', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def output(self) -> Optional[str]:
        return self._get('output', None, False)



@register
class AndroidTypeResponse(Model):
    _fields = {'action': ('action', None, False), 'ok': ('ok', None, False), 'output': ('output', None, False)}

    @property
    def action(self) -> Optional[str]:
        return self._get('action', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def output(self) -> Optional[str]:
        return self._get('output', None, False)



@register
class AndroidWaitResponse(Model):
    _fields = {'android_release': ('android_release', None, False), 'boot_completed': ('boot_completed', None, False), 'ready': ('ready', None, False), 'waited_ms': ('waited_ms', None, False)}

    @property
    def android_release(self) -> Optional[str]:
        return self._get('android_release', None, False)

    @property
    def boot_completed(self) -> Optional[bool]:
        return self._get('boot_completed', None, False)

    @property
    def ready(self) -> Optional[bool]:
        return self._get('ready', None, False)

    @property
    def waited_ms(self) -> Optional[int]:
        return self._get('waited_ms', None, False)



@register
class GetSandboxAuditResponse(Model):
    _fields = {'chain_valid': ('chain_valid', None, False), 'count': ('count', None, False), 'events': ('events', 'SandboxAuditEntry', True), 'project_id': ('project_id', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def chain_valid(self) -> Optional[bool]:
        return self._get('chain_valid', None, False)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def events(self) -> Optional[List["SandboxAuditEntry"]]:
        return self._get('events', "SandboxAuditEntry", True)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class WhyAwakeResponse(Model):
    _fields = {'auto_pause': ('auto_pause', None, False), 'awake_reasons': ('awake_reasons', None, False), 'broker_policy': ('broker_policy', None, False), 'estimated_cost_usd': ('estimated_cost_usd', None, False), 'meter': ('meter', 'BillingSandboxMeter', False), 'sandbox_id': ('sandbox_id', None, False), 'seconds_until_auto_pause': ('seconds_until_auto_pause', None, False), 'state': ('state', None, False)}

    @property
    def auto_pause(self) -> Optional[bool]:
        return self._get('auto_pause', None, False)

    @property
    def awake_reasons(self) -> Optional[List[str]]:
        return self._get('awake_reasons', None, False)

    @property
    def broker_policy(self) -> Optional[Dict[str, Any]]:
        return self._get('broker_policy', None, False)

    @property
    def estimated_cost_usd(self) -> Optional[float]:
        return self._get('estimated_cost_usd', None, False)

    @property
    def meter(self) -> Optional["BillingSandboxMeter"]:
        return self._get('meter', "BillingSandboxMeter", False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def seconds_until_auto_pause(self) -> Optional[int]:
        return self._get('seconds_until_auto_pause', None, False)

    @property
    def state(self) -> Optional[str]:
        return self._get('state', None, False)



@register
class ListSandboxBackupsResponse(Model):
    _fields = {'backups': ('backups', 'SandboxBackupRecord', True), 'count': ('count', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def backups(self) -> Optional[List["SandboxBackupRecord"]]:
        return self._get('backups', "SandboxBackupRecord", True)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class DeleteSandboxBackupResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class BranchSandboxResponseBranches(Model):
    _fields = {'branch_name': ('branch_name', None, False), 'mesh_hostname': ('mesh_hostname', None, False), 'mesh_ip': ('mesh_ip', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def branch_name(self) -> Optional[str]:
        return self._get('branch_name', None, False)

    @property
    def mesh_hostname(self) -> Optional[str]:
        return self._get('mesh_hostname', None, False)

    @property
    def mesh_ip(self) -> Optional[str]:
        return self._get('mesh_ip', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class BranchSandboxResponse(Model):
    _fields = {'branches': ('branches', 'BranchSandboxResponseBranches', True), 'requested': ('requested', None, False), 'source_checkpoint_id': ('source_checkpoint_id', None, False), 'source_sandbox_id': ('source_sandbox_id', None, False), 'succeeded': ('succeeded', None, False), 'template_id': ('template_id', None, False), 'workspace_bytes': ('workspace_bytes', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def branches(self) -> Optional[List["BranchSandboxResponseBranches"]]:
        return self._get('branches', "BranchSandboxResponseBranches", True)

    @property
    def requested(self) -> Optional[int]:
        return self._get('requested', None, False)

    @property
    def source_checkpoint_id(self) -> Optional[str]:
        return self._get('source_checkpoint_id', None, False)

    @property
    def source_sandbox_id(self) -> Optional[str]:
        return self._get('source_sandbox_id', None, False)

    @property
    def succeeded(self) -> Optional[int]:
        return self._get('succeeded', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def workspace_bytes(self) -> Optional[int]:
        return self._get('workspace_bytes', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class ListBucketsResponse(Model):
    _fields = {'mounts': ('mounts', 'BucketMount', True), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def mounts(self) -> Optional[List["BucketMount"]]:
        return self._get('mounts', "BucketMount", True)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class SyncBucketsResponse(Model):
    _fields = {'files_synced': ('files_synced', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def files_synced(self) -> Optional[int]:
        return self._get('files_synced', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class GetSandboxBudgetResponse(Model):
    _fields = {'by_service': ('by_service', None, False), 'month_utc': ('month_utc', None, False), 'monthly_cap_usd': ('monthly_cap_usd', None, False), 'remaining_usd': ('remaining_usd', None, False), 'sandbox_id': ('sandbox_id', None, False), 'spent_usd': ('spent_usd', None, False), 'top_up_usd': ('top_up_usd', None, False), 'total_limit_usd': ('total_limit_usd', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def by_service(self) -> Optional[Dict[str, float]]:
        return self._get('by_service', None, False)

    @property
    def month_utc(self) -> Optional[str]:
        return self._get('month_utc', None, False)

    @property
    def monthly_cap_usd(self) -> Optional[float]:
        return self._get('monthly_cap_usd', None, False)

    @property
    def remaining_usd(self) -> Optional[float]:
        return self._get('remaining_usd', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def spent_usd(self) -> Optional[float]:
        return self._get('spent_usd', None, False)

    @property
    def top_up_usd(self) -> Optional[float]:
        return self._get('top_up_usd', None, False)

    @property
    def total_limit_usd(self) -> Optional[float]:
        return self._get('total_limit_usd', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class PatchSandboxBudgetResponse(Model):
    _fields = {'by_service': ('by_service', None, False), 'month_utc': ('month_utc', None, False), 'monthly_cap_usd': ('monthly_cap_usd', None, False), 'remaining_usd': ('remaining_usd', None, False), 'sandbox_id': ('sandbox_id', None, False), 'spent_usd': ('spent_usd', None, False), 'top_up_usd': ('top_up_usd', None, False), 'total_limit_usd': ('total_limit_usd', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def by_service(self) -> Optional[Dict[str, float]]:
        return self._get('by_service', None, False)

    @property
    def month_utc(self) -> Optional[str]:
        return self._get('month_utc', None, False)

    @property
    def monthly_cap_usd(self) -> Optional[float]:
        return self._get('monthly_cap_usd', None, False)

    @property
    def remaining_usd(self) -> Optional[float]:
        return self._get('remaining_usd', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def spent_usd(self) -> Optional[float]:
        return self._get('spent_usd', None, False)

    @property
    def top_up_usd(self) -> Optional[float]:
        return self._get('top_up_usd', None, False)

    @property
    def total_limit_usd(self) -> Optional[float]:
        return self._get('total_limit_usd', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class TopUpSandboxBudgetResponse(Model):
    _fields = {'by_service': ('by_service', None, False), 'month_utc': ('month_utc', None, False), 'monthly_cap_usd': ('monthly_cap_usd', None, False), 'remaining_usd': ('remaining_usd', None, False), 'sandbox_id': ('sandbox_id', None, False), 'spent_usd': ('spent_usd', None, False), 'top_up_usd': ('top_up_usd', None, False), 'total_limit_usd': ('total_limit_usd', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def by_service(self) -> Optional[Dict[str, float]]:
        return self._get('by_service', None, False)

    @property
    def month_utc(self) -> Optional[str]:
        return self._get('month_utc', None, False)

    @property
    def monthly_cap_usd(self) -> Optional[float]:
        return self._get('monthly_cap_usd', None, False)

    @property
    def remaining_usd(self) -> Optional[float]:
        return self._get('remaining_usd', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def spent_usd(self) -> Optional[float]:
        return self._get('spent_usd', None, False)

    @property
    def top_up_usd(self) -> Optional[float]:
        return self._get('top_up_usd', None, False)

    @property
    def total_limit_usd(self) -> Optional[float]:
        return self._get('total_limit_usd', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class ChannelWebhookResponse(Model):
    _fields = {'challenge': ('challenge', None, False), 'channel': ('channel', None, False), 'chat_id': ('chat_id', None, False), 'ignored': ('ignored', None, False), 'ok': ('ok', None, False), 'reason': ('reason', None, False), 'reply': ('reply', None, False), 'sandbox_id': ('sandbox_id', None, False), 'session_id': ('session_id', None, False)}

    @property
    def challenge(self) -> Optional[str]:
        return self._get('challenge', None, False)

    @property
    def channel(self) -> Optional[str]:
        return self._get('channel', None, False)

    @property
    def chat_id(self) -> Optional[str]:
        return self._get('chat_id', None, False)

    @property
    def ignored(self) -> Optional[bool]:
        return self._get('ignored', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def reason(self) -> Optional[str]:
        return self._get('reason', None, False)

    @property
    def reply(self) -> Optional[str]:
        return self._get('reply', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)



@register
class ListCheckpointsResponse(Model):
    _fields = {'checkpoints': ('checkpoints', 'CheckpointRecord', True), 'count': ('count', None, False), 'head_checkpoint_id': ('head_checkpoint_id', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def checkpoints(self) -> Optional[List["CheckpointRecord"]]:
        return self._get('checkpoints', "CheckpointRecord", True)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def head_checkpoint_id(self) -> Optional[str]:
        return self._get('head_checkpoint_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class RollbackCheckpointResponse(Model):
    _fields = {'head_checkpoint_id': ('head_checkpoint_id', None, False), 'label': ('label', None, False), 'rollback_ms': ('rollback_ms', None, False), 'rolled_back_to': ('rolled_back_to', None, False), 'sandbox_id': ('sandbox_id', None, False), 'size_bytes': ('size_bytes', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def head_checkpoint_id(self) -> Optional[str]:
        return self._get('head_checkpoint_id', None, False)

    @property
    def label(self) -> Optional[str]:
        return self._get('label', None, False)

    @property
    def rollback_ms(self) -> Optional[int]:
        return self._get('rollback_ms', None, False)

    @property
    def rolled_back_to(self) -> Optional[str]:
        return self._get('rolled_back_to', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def size_bytes(self) -> Optional[int]:
        return self._get('size_bytes', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class ConnectSandboxResponse(Model):
    _fields = {'alias': ('alias', None, False), 'clientID': ('client_id', None, False), 'envdAccessToken': ('envd_access_token', None, False), 'envdVersion': ('envd_version', None, False), 'sandboxID': ('sandbox_id', None, False), 'templateID': ('template_id', None, False)}

    @property
    def alias(self) -> Optional[str]:
        return self._get('alias', None, False)

    @property
    def client_id(self) -> Optional[str]:
        return self._get('clientID', None, False)

    @property
    def envd_access_token(self) -> Optional[str]:
        return self._get('envdAccessToken', None, False)

    @property
    def envd_version(self) -> Optional[str]:
        return self._get('envdVersion', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandboxID', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('templateID', None, False)



@register
class DesktopCDPResponse(Model):
    _fields = {'browser': ('browser', None, False), 'cdp_base_url': ('cdp_base_url', None, False), 'cdp_http_url': ('cdp_http_url', None, False), 'cdp_token': ('cdp_token', None, False), 'cdp_version_url': ('cdp_version_url', None, False), 'cdp_ws_url': ('cdp_ws_url', None, False), 'expires_at': ('expires_at', None, False), 'internal_port': ('internal_port', None, False), 'novnc_url': ('novnc_url', None, False), 'port': ('port', None, False), 'private': ('private', None, False), 'protocol_version': ('protocol_version', None, False), 'sandbox_id': ('sandbox_id', None, False), 'user_agent': ('user_agent', None, False)}

    @property
    def browser(self) -> Optional[str]:
        return self._get('browser', None, False)

    @property
    def cdp_base_url(self) -> Optional[str]:
        return self._get('cdp_base_url', None, False)

    @property
    def cdp_http_url(self) -> Optional[str]:
        return self._get('cdp_http_url', None, False)

    @property
    def cdp_token(self) -> Optional[str]:
        return self._get('cdp_token', None, False)

    @property
    def cdp_version_url(self) -> Optional[str]:
        return self._get('cdp_version_url', None, False)

    @property
    def cdp_ws_url(self) -> Optional[str]:
        return self._get('cdp_ws_url', None, False)

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def internal_port(self) -> Optional[int]:
        return self._get('internal_port', None, False)

    @property
    def novnc_url(self) -> Optional[str]:
        return self._get('novnc_url', None, False)

    @property
    def port(self) -> Optional[int]:
        return self._get('port', None, False)

    @property
    def private(self) -> Optional[bool]:
        return self._get('private', None, False)

    @property
    def protocol_version(self) -> Optional[str]:
        return self._get('protocol_version', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def user_agent(self) -> Optional[str]:
        return self._get('user_agent', None, False)



@register
class DesktopClickResponse(Model):
    _fields = {'button': ('button', None, False), 'clicks': ('clicks', None, False), 'ok': ('ok', None, False), 'x': ('x', None, False), 'y': ('y', None, False)}

    @property
    def button(self) -> Optional[str]:
        return self._get('button', None, False)

    @property
    def clicks(self) -> Optional[int]:
        return self._get('clicks', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def x(self) -> Optional[int]:
        return self._get('x', None, False)

    @property
    def y(self) -> Optional[int]:
        return self._get('y', None, False)



@register
class DesktopCursorResponse(Model):
    _fields = {'x': ('x', None, False), 'y': ('y', None, False)}

    @property
    def x(self) -> Optional[int]:
        return self._get('x', None, False)

    @property
    def y(self) -> Optional[int]:
        return self._get('y', None, False)



@register
class DesktopDragResponse(Model):
    _fields = {'from_x': ('from_x', None, False), 'from_y': ('from_y', None, False), 'ok': ('ok', None, False), 'to_x': ('to_x', None, False), 'to_y': ('to_y', None, False)}

    @property
    def from_x(self) -> Optional[int]:
        return self._get('from_x', None, False)

    @property
    def from_y(self) -> Optional[int]:
        return self._get('from_y', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def to_x(self) -> Optional[int]:
        return self._get('to_x', None, False)

    @property
    def to_y(self) -> Optional[int]:
        return self._get('to_y', None, False)



@register
class DesktopKeyResponse(Model):
    _fields = {'key': ('key', None, False), 'ok': ('ok', None, False)}

    @property
    def key(self) -> Optional[str]:
        return self._get('key', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)



@register
class DesktopLaunchResponse(Model):
    _fields = {'browser': ('browser', None, False), 'launched': ('launched', None, False), 'pid': ('pid', None, False), 'url': ('url', None, False)}

    @property
    def browser(self) -> Optional[str]:
        return self._get('browser', None, False)

    @property
    def launched(self) -> Optional[bool]:
        return self._get('launched', None, False)

    @property
    def pid(self) -> Optional[int]:
        return self._get('pid', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class DesktopMouseResponse(Model):
    _fields = {'ok': ('ok', None, False), 'action': ('action', None, False), 'button': ('button', None, False)}

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def action(self) -> Optional[str]:
        return self._get('action', None, False)

    @property
    def button(self) -> Optional[str]:
        return self._get('button', None, False)



@register
class DesktopMoveResponse(Model):
    _fields = {'ok': ('ok', None, False), 'x': ('x', None, False), 'y': ('y', None, False)}

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def x(self) -> Optional[int]:
        return self._get('x', None, False)

    @property
    def y(self) -> Optional[int]:
        return self._get('y', None, False)



@register
class DesktopOpenResponse(Model):
    _fields = {'opened': ('opened', None, False), 'target': ('target', None, False), 'pid': ('pid', None, False)}

    @property
    def opened(self) -> Optional[bool]:
        return self._get('opened', None, False)

    @property
    def target(self) -> Optional[str]:
        return self._get('target', None, False)

    @property
    def pid(self) -> Optional[int]:
        return self._get('pid', None, False)



@register
class DesktopScreenResponse(Model):
    _fields = {'width': ('width', None, False), 'height': ('height', None, False)}

    @property
    def width(self) -> Optional[int]:
        return self._get('width', None, False)

    @property
    def height(self) -> Optional[int]:
        return self._get('height', None, False)



@register
class DesktopResizeResponse(Model):
    _fields = {'width': ('width', None, False), 'height': ('height', None, False), 'restarted': ('restarted', None, False)}

    @property
    def width(self) -> Optional[int]:
        return self._get('width', None, False)

    @property
    def height(self) -> Optional[int]:
        return self._get('height', None, False)

    @property
    def restarted(self) -> Optional[bool]:
        return self._get('restarted', None, False)



@register
class DesktopScreenshotResponse(Model):
    _fields = {'bytes': ('bytes', None, False), 'format': ('format', None, False), 'height': ('height', None, False), 'image_base64': ('image_base64', None, False), 'width': ('width', None, False)}

    @property
    def bytes(self) -> Optional[int]:
        return self._get('bytes', None, False)

    @property
    def format(self) -> Optional[str]:
        return self._get('format', None, False)

    @property
    def height(self) -> Optional[int]:
        return self._get('height', None, False)

    @property
    def image_base64(self) -> Optional[str]:
        return self._get('image_base64', None, False)

    @property
    def width(self) -> Optional[int]:
        return self._get('width', None, False)



@register
class DesktopScrollResponse(Model):
    _fields = {'clicks': ('clicks', None, False), 'direction': ('direction', None, False), 'ok': ('ok', None, False)}

    @property
    def clicks(self) -> Optional[int]:
        return self._get('clicks', None, False)

    @property
    def direction(self) -> Optional[str]:
        return self._get('direction', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)



@register
class DesktopStreamResponse(Model):
    _fields = {'base_url': ('base_url', None, False), 'display': ('display', None, False), 'expires_at': ('expires_at', None, False), 'port': ('port', None, False), 'private': ('private', None, False), 'sandbox_id': ('sandbox_id', None, False), 'stream_url': ('stream_url', None, False), 'token': ('token', None, False)}

    @property
    def base_url(self) -> Optional[str]:
        return self._get('base_url', None, False)

    @property
    def display(self) -> Optional[str]:
        return self._get('display', None, False)

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def port(self) -> Optional[int]:
        return self._get('port', None, False)

    @property
    def private(self) -> Optional[bool]:
        return self._get('private', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def stream_url(self) -> Optional[str]:
        return self._get('stream_url', None, False)

    @property
    def token(self) -> Optional[str]:
        return self._get('token', None, False)



@register
class DesktopTypeResponse(Model):
    _fields = {'chars': ('chars', None, False), 'ok': ('ok', None, False)}

    @property
    def chars(self) -> Optional[int]:
        return self._get('chars', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)



@register
class DesktopWindowsResponse(Model):
    _fields = {'windows': ('windows', 'DesktopWindow', True)}

    @property
    def windows(self) -> Optional[List["DesktopWindow"]]:
        return self._get('windows', "DesktopWindow", True)



@register
class DesktopWindowFocusResponse(Model):
    _fields = {'id': ('id', None, False), 'focused': ('focused', None, False)}

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def focused(self) -> Optional[bool]:
        return self._get('focused', None, False)



@register
class GetSandboxEventsResponse(Model):
    _fields = {'count': ('count', None, False), 'events': ('events', 'BillingBilledEvent', True), 'from': ('from_', None, False), 'sandbox_id': ('sandbox_id', None, False), 'to': ('to', None, False)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def events(self) -> Optional[List["BillingBilledEvent"]]:
        return self._get('events', "BillingBilledEvent", True)

    @property
    def from_(self) -> Optional[str]:
        return self._get('from', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def to(self) -> Optional[str]:
        return self._get('to', None, False)



@register
class FilesArchivePostResponse(Model):
    _fields = {'path': ('path', None, False), 'files': ('files', None, False)}

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def files(self) -> Optional[int]:
        """Regular files extracted."""
        return self._get('files', None, False)



@register
class ForkSandboxResponse(Model):
    _fields = {'auto_pause': ('auto_pause', None, False), 'forked_sandbox_id': ('forked_sandbox_id', None, False), 'project_id': ('project_id', None, False), 'rotated_envd_token': ('rotated_envd_token', None, False), 'source_sandbox_id': ('source_sandbox_id', None, False), 'template_id': ('template_id', None, False), 'workspace_bytes': ('workspace_bytes', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def auto_pause(self) -> Optional[bool]:
        return self._get('auto_pause', None, False)

    @property
    def forked_sandbox_id(self) -> Optional[str]:
        return self._get('forked_sandbox_id', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def rotated_envd_token(self) -> Optional[bool]:
        return self._get('rotated_envd_token', None, False)

    @property
    def source_sandbox_id(self) -> Optional[str]:
        return self._get('source_sandbox_id', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('template_id', None, False)

    @property
    def workspace_bytes(self) -> Optional[int]:
        return self._get('workspace_bytes', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class FsChmodResponse(Model):
    _fields = {'path': ('path', None, False), 'mode': ('mode', None, False)}

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def mode(self) -> Optional[str]:
        return self._get('mode', None, False)



@register
class FsDeleteResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'path': ('path', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)



@register
class FsFindResponse(Model):
    _fields = {'paths': ('paths', None, False), 'count': ('count', None, False)}

    @property
    def paths(self) -> Optional[List[str]]:
        return self._get('paths', None, False)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)



@register
class FsListResponseEntries(Model):
    _fields = {'is_dir': ('is_dir', None, False), 'mod_time': ('mod_time', None, False), 'mode': ('mode', None, False), 'name': ('name', None, False), 'path': ('path', None, False), 'size': ('size', None, False)}

    @property
    def is_dir(self) -> Optional[bool]:
        return self._get('is_dir', None, False)

    @property
    def mod_time(self) -> Optional[str]:
        return self._get('mod_time', None, False)

    @property
    def mode(self) -> Optional[str]:
        return self._get('mode', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def size(self) -> Optional[int]:
        return self._get('size', None, False)



@register
class FsListResponse(Model):
    _fields = {'entries': ('entries', 'FsListResponseEntries', True), 'path': ('path', None, False)}

    @property
    def entries(self) -> Optional[List["FsListResponseEntries"]]:
        return self._get('entries', "FsListResponseEntries", True)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)



@register
class FsMkdirResponse(Model):
    _fields = {'created': ('created', None, False), 'path': ('path', None, False)}

    @property
    def created(self) -> Optional[bool]:
        return self._get('created', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)



@register
class FsMoveResponse(Model):
    _fields = {'from': ('from_', None, False), 'moved': ('moved', None, False), 'to': ('to', None, False)}

    @property
    def from_(self) -> Optional[str]:
        return self._get('from', None, False)

    @property
    def moved(self) -> Optional[bool]:
        return self._get('moved', None, False)

    @property
    def to(self) -> Optional[str]:
        return self._get('to', None, False)



@register
class PresignFileResponse(Model):
    _fields = {'expires_at': ('expires_at', None, False), 'method': ('method', None, False), 'path': ('path', None, False), 'sandbox_id': ('sandbox_id', None, False), 'token': ('token', None, False), 'url': ('url', None, False)}

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def method(self) -> Optional[str]:
        return self._get('method', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def token(self) -> Optional[str]:
        return self._get('token', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class FsReplaceResponse(Model):
    _fields = {'files_modified': ('files_modified', None, False), 'replacements': ('replacements', None, False)}

    @property
    def files_modified(self) -> Optional[List[str]]:
        return self._get('files_modified', None, False)

    @property
    def replacements(self) -> Optional[int]:
        return self._get('replacements', None, False)



@register
class FsSearchResponseMatches(Model):
    _fields = {'file': ('file', None, False), 'line': ('line', None, False), 'text': ('text', None, False)}

    @property
    def file(self) -> Optional[str]:
        return self._get('file', None, False)

    @property
    def line(self) -> Optional[int]:
        return self._get('line', None, False)

    @property
    def text(self) -> Optional[str]:
        return self._get('text', None, False)



@register
class FsSearchResponse(Model):
    _fields = {'count': ('count', None, False), 'matches': ('matches', 'FsSearchResponseMatches', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def matches(self) -> Optional[List["FsSearchResponseMatches"]]:
        return self._get('matches', "FsSearchResponseMatches", True)



@register
class FsStatResponse(Model):
    _fields = {'exists': ('exists', None, False), 'name': ('name', None, False), 'path': ('path', None, False), 'is_dir': ('is_dir', None, False), 'is_symlink': ('is_symlink', None, False), 'size': ('size', None, False), 'mode': ('mode', None, False), 'owner': ('owner', None, False), 'group': ('group', None, False), 'mod_time': ('mod_time', None, False)}

    @property
    def exists(self) -> Optional[bool]:
        return self._get('exists', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def is_dir(self) -> Optional[bool]:
        return self._get('is_dir', None, False)

    @property
    def is_symlink(self) -> Optional[bool]:
        return self._get('is_symlink', None, False)

    @property
    def size(self) -> Optional[int]:
        return self._get('size', None, False)

    @property
    def mode(self) -> Optional[str]:
        """Permission bits in octal, e.g. `0o644`."""
        return self._get('mode', None, False)

    @property
    def owner(self) -> Optional[str]:
        return self._get('owner', None, False)

    @property
    def group(self) -> Optional[str]:
        return self._get('group', None, False)

    @property
    def mod_time(self) -> Optional[str]:
        return self._get('mod_time', None, False)



@register
class FsWriteResponse(Model):
    _fields = {'bytes': ('bytes', None, False), 'path': ('path', None, False)}

    @property
    def bytes(self) -> Optional[int]:
        return self._get('bytes', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)



@register
class GitAddResponse(Model):
    _fields = {'staged': ('staged', None, False)}

    @property
    def staged(self) -> Optional[List[str]]:
        return self._get('staged', None, False)



@register
class GitBranchesResponse(Model):
    _fields = {'branches': ('branches', None, False), 'current': ('current', None, False)}

    @property
    def branches(self) -> Optional[List[str]]:
        return self._get('branches', None, False)

    @property
    def current(self) -> Optional[str]:
        return self._get('current', None, False)



@register
class GitCheckoutResponse(Model):
    _fields = {'branch': ('branch', None, False), 'checked_out': ('checked_out', None, False)}

    @property
    def branch(self) -> Optional[str]:
        return self._get('branch', None, False)

    @property
    def checked_out(self) -> Optional[bool]:
        return self._get('checked_out', None, False)



@register
class GitCloneResponse(Model):
    _fields = {'cloned': ('cloned', None, False), 'path': ('path', None, False)}

    @property
    def cloned(self) -> Optional[bool]:
        return self._get('cloned', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)



@register
class GitCommitResponse(Model):
    _fields = {'message': ('message', None, False), 'sha': ('sha', None, False)}

    @property
    def message(self) -> Optional[str]:
        return self._get('message', None, False)

    @property
    def sha(self) -> Optional[str]:
        return self._get('sha', None, False)



@register
class GitPullResponse(Model):
    _fields = {'action': ('action', None, False), 'ok': ('ok', None, False), 'output': ('output', None, False)}

    @property
    def action(self) -> Optional[str]:
        return self._get('action', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def output(self) -> Optional[str]:
        return self._get('output', None, False)



@register
class GitPushResponse(Model):
    _fields = {'action': ('action', None, False), 'ok': ('ok', None, False), 'output': ('output', None, False)}

    @property
    def action(self) -> Optional[str]:
        return self._get('action', None, False)

    @property
    def ok(self) -> Optional[bool]:
        return self._get('ok', None, False)

    @property
    def output(self) -> Optional[str]:
        return self._get('output', None, False)



@register
class GitStatusResponse(Model):
    _fields = {'branch': ('branch', None, False), 'path': ('path', None, False), 'staged': ('staged', None, False), 'unstaged': ('unstaged', None, False), 'untracked': ('untracked', None, False)}

    @property
    def branch(self) -> Optional[str]:
        return self._get('branch', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def staged(self) -> Optional[List[Any]]:
        return self._get('staged', None, False)

    @property
    def unstaged(self) -> Optional[List[Any]]:
        return self._get('unstaged', None, False)

    @property
    def untracked(self) -> Optional[List[Any]]:
        return self._get('untracked', None, False)



@register
class ListSandboxIntegrationsResponse(Model):
    _fields = {'connections': ('connections', 'SandboxIntegrationConnection', True), 'count': ('count', None, False), 'entity_id': ('entity_id', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def connections(self) -> Optional[List["SandboxIntegrationConnection"]]:
        return self._get('connections', "SandboxIntegrationConnection", True)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def entity_id(self) -> Optional[str]:
        return self._get('entity_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class ListIntegrationsCatalogResponse(Model):
    _fields = {'composio_configured': ('composio_configured', None, False), 'count': ('count', None, False), 'entity_id': ('entity_id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'toolkits': ('toolkits', 'IntegrationCatalogEntry', True)}

    @property
    def composio_configured(self) -> Optional[bool]:
        return self._get('composio_configured', None, False)

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def entity_id(self) -> Optional[str]:
        return self._get('entity_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def toolkits(self) -> Optional[List["IntegrationCatalogEntry"]]:
        return self._get('toolkits', "IntegrationCatalogEntry", True)



@register
class DeleteSandboxIntegrationResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class CreateCodeContextResponse(Model):
    _fields = {'context_id': ('context_id', None, False), 'created_at': ('created_at', None, False), 'cwd': ('cwd', None, False), 'language': ('language', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def context_id(self) -> Optional[str]:
        return self._get('context_id', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def cwd(self) -> Optional[str]:
        return self._get('cwd', None, False)

    @property
    def language(self) -> Optional[str]:
        return self._get('language', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class ListCodeContextsResponseContexts(Model):
    _fields = {'context_id': ('context_id', None, False), 'language': ('language', None, False), 'pid': ('pid', None, False)}

    @property
    def context_id(self) -> Optional[str]:
        return self._get('context_id', None, False)

    @property
    def language(self) -> Optional[str]:
        return self._get('language', None, False)

    @property
    def pid(self) -> Optional[int]:
        return self._get('pid', None, False)



@register
class ListCodeContextsResponse(Model):
    _fields = {'contexts': ('contexts', 'ListCodeContextsResponseContexts', True)}

    @property
    def contexts(self) -> Optional[List["ListCodeContextsResponseContexts"]]:
        return self._get('contexts', "ListCodeContextsResponseContexts", True)



@register
class DeleteCodeContextResponse(Model):
    _fields = {'context_id': ('context_id', None, False), 'deleted': ('deleted', None, False)}

    @property
    def context_id(self) -> Optional[str]:
        return self._get('context_id', None, False)

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)



@register
class SandboxMCPResponseError(Model):
    _fields = {'code': ('code', None, False), 'message': ('message', None, False)}

    @property
    def code(self) -> Optional[int]:
        return self._get('code', None, False)

    @property
    def message(self) -> Optional[str]:
        return self._get('message', None, False)



@register
class SandboxMCPResponse(Model):
    _fields = {'error': ('error', 'SandboxMCPResponseError', False), 'id': ('id', None, False), 'jsonrpc': ('jsonrpc', None, False), 'result': ('result', None, False)}

    @property
    def error(self) -> Optional["SandboxMCPResponseError"]:
        return self._get('error', "SandboxMCPResponseError", False)

    @property
    def id(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('id', None, False)

    @property
    def jsonrpc(self) -> Optional[str]:
        return self._get('jsonrpc', None, False)

    @property
    def result(self) -> Optional[Any]:
        """Any JSON value."""
        return self._get('result', None, False)



@register
class ConfigureSandboxMCPResponse(Model):
    _fields = {'configured': ('configured', None, False), 'include_builtins': ('include_builtins', None, False), 'mcp_token': ('mcp_token', None, False), 'mcp_url': ('mcp_url', None, False), 'sandbox_id': ('sandbox_id', None, False), 'servers': ('servers', 'MCPServerInfo', True), 'token_prefix': ('token_prefix', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def configured(self) -> Optional[bool]:
        return self._get('configured', None, False)

    @property
    def include_builtins(self) -> Optional[bool]:
        return self._get('include_builtins', None, False)

    @property
    def mcp_token(self) -> Optional[str]:
        return self._get('mcp_token', None, False)

    @property
    def mcp_url(self) -> Optional[str]:
        return self._get('mcp_url', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def servers(self) -> Optional[List["MCPServerInfo"]]:
        return self._get('servers', "MCPServerInfo", True)

    @property
    def token_prefix(self) -> Optional[str]:
        return self._get('token_prefix', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class GetSandboxMCPResponse(Model):
    _fields = {'configured': ('configured', None, False), 'include_builtins': ('include_builtins', None, False), 'mcp_url': ('mcp_url', None, False), 'sandbox_id': ('sandbox_id', None, False), 'servers': ('servers', 'MCPServerInfo', True), 'token_prefix': ('token_prefix', None, False), 'updated_at': ('updated_at', None, False)}

    @property
    def configured(self) -> Optional[bool]:
        return self._get('configured', None, False)

    @property
    def include_builtins(self) -> Optional[bool]:
        return self._get('include_builtins', None, False)

    @property
    def mcp_url(self) -> Optional[str]:
        return self._get('mcp_url', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def servers(self) -> Optional[List["MCPServerInfo"]]:
        return self._get('servers', "MCPServerInfo", True)

    @property
    def token_prefix(self) -> Optional[str]:
        return self._get('token_prefix', None, False)

    @property
    def updated_at(self) -> Optional[str]:
        return self._get('updated_at', None, False)



@register
class GetSandboxMeshResponse(Model):
    _fields = {'aliases': ('aliases', None, False), 'enabled': ('enabled', None, False), 'exposed_ports': ('exposed_ports', None, False), 'hostname': ('hostname', None, False), 'mesh_token': ('mesh_token', None, False), 'name': ('name', None, False), 'peers': ('peers', None, False), 'private_ip': ('private_ip', None, False), 'project_id': ('project_id', None, False), 'proxy_base': ('proxy_base', None, False), 'sandbox_id': ('sandbox_id', None, False), 'subnet_cidr': ('subnet_cidr', None, False)}

    @property
    def aliases(self) -> Optional[List[str]]:
        return self._get('aliases', None, False)

    @property
    def enabled(self) -> Optional[bool]:
        return self._get('enabled', None, False)

    @property
    def exposed_ports(self) -> Optional[List[int]]:
        return self._get('exposed_ports', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def mesh_token(self) -> Optional[str]:
        return self._get('mesh_token', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def peers(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('peers', None, False)

    @property
    def private_ip(self) -> Optional[str]:
        return self._get('private_ip', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def proxy_base(self) -> Optional[str]:
        return self._get('proxy_base', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def subnet_cidr(self) -> Optional[str]:
        return self._get('subnet_cidr', None, False)



@register
class SyncMeshHostsResponse(Model):
    _fields = {'peers_count': ('peers_count', None, False), 'sandbox_id': ('sandbox_id', None, False), 'subnet_cidr': ('subnet_cidr', None, False), 'synced': ('synced', None, False)}

    @property
    def peers_count(self) -> Optional[int]:
        return self._get('peers_count', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def subnet_cidr(self) -> Optional[str]:
        return self._get('subnet_cidr', None, False)

    @property
    def synced(self) -> Optional[bool]:
        return self._get('synced', None, False)



@register
class GetSandboxMetricsResponseLimits(Model):
    _fields = {'cpu_cores': ('cpu_cores', None, False), 'disk_bytes': ('disk_bytes', None, False), 'memory_bytes': ('memory_bytes', None, False)}

    @property
    def cpu_cores(self) -> Optional[int]:
        return self._get('cpu_cores', None, False)

    @property
    def disk_bytes(self) -> Optional[int]:
        return self._get('disk_bytes', None, False)

    @property
    def memory_bytes(self) -> Optional[int]:
        return self._get('memory_bytes', None, False)



@register
class GetSandboxMetricsResponseSeries(Model):
    _fields = {'cpu_cores': ('cpu_cores', None, False), 'disk_bytes': ('disk_bytes', None, False), 'memory_bytes': ('memory_bytes', None, False)}

    @property
    def cpu_cores(self) -> Optional[List[List[Any]]]:
        return self._get('cpu_cores', None, False)

    @property
    def disk_bytes(self) -> Optional[List[List[Any]]]:
        return self._get('disk_bytes', None, False)

    @property
    def memory_bytes(self) -> Optional[List[List[Any]]]:
        return self._get('memory_bytes', None, False)



@register
class GetSandboxMetricsResponse(Model):
    _fields = {'fetched_at': ('fetched_at', None, False), 'hours': ('hours', None, False), 'limits': ('limits', 'GetSandboxMetricsResponseLimits', False), 'sandbox_id': ('sandbox_id', None, False), 'series': ('series', 'GetSandboxMetricsResponseSeries', False), 'step_seconds': ('step_seconds', None, False)}

    @property
    def fetched_at(self) -> Optional[int]:
        return self._get('fetched_at', None, False)

    @property
    def hours(self) -> Optional[int]:
        return self._get('hours', None, False)

    @property
    def limits(self) -> Optional["GetSandboxMetricsResponseLimits"]:
        return self._get('limits', "GetSandboxMetricsResponseLimits", False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def series(self) -> Optional["GetSandboxMetricsResponseSeries"]:
        return self._get('series', "GetSandboxMetricsResponseSeries", False)

    @property
    def step_seconds(self) -> Optional[int]:
        return self._get('step_seconds', None, False)



@register
class SetPreviewPolicyResponse(Model):
    _fields = {'private': ('private', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def private(self) -> Optional[bool]:
        return self._get('private', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class CreatePreviewTokenResponse(Model):
    _fields = {'base_url': ('base_url', None, False), 'expires_at': ('expires_at', None, False), 'header': ('header', None, False), 'port': ('port', None, False), 'private': ('private', None, False), 'sandbox_id': ('sandbox_id', None, False), 'token': ('token', None, False), 'url': ('url', None, False)}

    @property
    def base_url(self) -> Optional[str]:
        return self._get('base_url', None, False)

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def header(self) -> Optional[str]:
        return self._get('header', None, False)

    @property
    def port(self) -> Optional[int]:
        return self._get('port', None, False)

    @property
    def private(self) -> Optional[bool]:
        return self._get('private', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def token(self) -> Optional[str]:
        return self._get('token', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class ListProcessesResponse(Model):
    _fields = {'processes': ('processes', 'ProcessInfo', True)}

    @property
    def processes(self) -> Optional[List["ProcessInfo"]]:
        return self._get('processes', "ProcessInfo", True)



@register
class ProcessSignalResponse(Model):
    _fields = {'pid': ('pid', None, False), 'signal': ('signal', None, False)}

    @property
    def pid(self) -> Optional[int]:
        return self._get('pid', None, False)

    @property
    def signal(self) -> Optional[str]:
        return self._get('signal', None, False)



@register
class ProcessStdinResponse(Model):
    _fields = {'bytes': ('bytes', None, False)}

    @property
    def bytes(self) -> Optional[int]:
        return self._get('bytes', None, False)



@register
class ProcessStdinCloseResponse(Model):
    _fields = {'closed': ('closed', None, False)}

    @property
    def closed(self) -> Optional[bool]:
        return self._get('closed', None, False)



@register
class ListPublicPortsResponse(Model):
    _fields = {'count': ('count', None, False), 'public_ports': ('public_ports', 'PublicPort', True), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def public_ports(self) -> Optional[List["PublicPort"]]:
        return self._get('public_ports', "PublicPort", True)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class DeletePublicPortResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class ResizeSandboxResponseResources(Model):
    _fields = {'cpu': ('cpu', None, False), 'disk_mb': ('disk_mb', None, False), 'memory_mb': ('memory_mb', None, False)}

    @property
    def cpu(self) -> Optional[int]:
        return self._get('cpu', None, False)

    @property
    def disk_mb(self) -> Optional[int]:
        return self._get('disk_mb', None, False)

    @property
    def memory_mb(self) -> Optional[int]:
        return self._get('memory_mb', None, False)



@register
class ResizeSandboxResponse(Model):
    _fields = {'active_backend': ('active_backend', None, False), 'hourly_estimate_usd': ('hourly_estimate_usd', None, False), 'id': ('id', None, False), 'migrated': ('migrated', None, False), 'resources': ('resources', 'ResizeSandboxResponseResources', False), 'sandbox_id': ('sandbox_id', None, False), 'status': ('status', None, False), 'template': ('template', None, False)}

    @property
    def active_backend(self) -> Optional[str]:
        return self._get('active_backend', None, False)

    @property
    def hourly_estimate_usd(self) -> Optional[float]:
        return self._get('hourly_estimate_usd', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def migrated(self) -> Optional[bool]:
        return self._get('migrated', None, False)

    @property
    def resources(self) -> Optional["ResizeSandboxResponseResources"]:
        return self._get('resources', "ResizeSandboxResponseResources", False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)

    @property
    def template(self) -> Optional[str]:
        return self._get('template', None, False)



@register
class RestoreSandboxBackupResponse(Model):
    _fields = {'backup_id': ('backup_id', None, False), 'boot_hooks': ('boot_hooks', None, False), 'restored': ('restored', None, False), 'sandbox_id': ('sandbox_id', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def backup_id(self) -> Optional[str]:
        return self._get('backup_id', None, False)

    @property
    def boot_hooks(self) -> Optional[Dict[str, Any]]:
        return self._get('boot_hooks', None, False)

    @property
    def restored(self) -> Optional[bool]:
        return self._get('restored', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class ResumeSandboxResponse(Model):
    _fields = {'alias': ('alias', None, False), 'clientID': ('client_id', None, False), 'envdAccessToken': ('envd_access_token', None, False), 'envdVersion': ('envd_version', None, False), 'sandboxID': ('sandbox_id', None, False), 'templateID': ('template_id', None, False)}

    @property
    def alias(self) -> Optional[str]:
        return self._get('alias', None, False)

    @property
    def client_id(self) -> Optional[str]:
        return self._get('clientID', None, False)

    @property
    def envd_access_token(self) -> Optional[str]:
        return self._get('envdAccessToken', None, False)

    @property
    def envd_version(self) -> Optional[str]:
        return self._get('envdVersion', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandboxID', None, False)

    @property
    def template_id(self) -> Optional[str]:
        return self._get('templateID', None, False)



@register
class RevokeSandboxResponse(Model):
    _fields = {'closed_conns': ('closed_conns', None, False), 'revoked': ('revoked', None, False)}

    @property
    def closed_conns(self) -> Optional[int]:
        return self._get('closed_conns', None, False)

    @property
    def revoked(self) -> Optional[bool]:
        return self._get('revoked', None, False)



@register
class GetScaleToZeroResponse(Model):
    _fields = {'cooldown_seconds': ('cooldown_seconds', None, False), 'enabled': ('enabled', None, False), 'last_activity_at': ('last_activity_at', None, False), 'last_standby_at': ('last_standby_at', None, False), 'last_wake_at': ('last_wake_at', None, False), 'last_wake_latency_ms': ('last_wake_latency_ms', None, False), 'notify_command': ('notify_command', None, False), 'notify_ms': ('notify_ms', None, False), 'sandbox_id': ('sandbox_id', None, False), 'seconds_until_standby': ('seconds_until_standby', None, False), 'standby_count': ('standby_count', None, False), 'state': ('state', None, False), 'wake_count': ('wake_count', None, False), 'wake_timeout_seconds': ('wake_timeout_seconds', None, False)}

    @property
    def cooldown_seconds(self) -> Optional[int]:
        return self._get('cooldown_seconds', None, False)

    @property
    def enabled(self) -> Optional[bool]:
        return self._get('enabled', None, False)

    @property
    def last_activity_at(self) -> Optional[str]:
        return self._get('last_activity_at', None, False)

    @property
    def last_standby_at(self) -> Optional[str]:
        return self._get('last_standby_at', None, False)

    @property
    def last_wake_at(self) -> Optional[str]:
        return self._get('last_wake_at', None, False)

    @property
    def last_wake_latency_ms(self) -> Optional[int]:
        return self._get('last_wake_latency_ms', None, False)

    @property
    def notify_command(self) -> Optional[str]:
        return self._get('notify_command', None, False)

    @property
    def notify_ms(self) -> Optional[int]:
        return self._get('notify_ms', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def seconds_until_standby(self) -> Optional[int]:
        return self._get('seconds_until_standby', None, False)

    @property
    def standby_count(self) -> Optional[int]:
        return self._get('standby_count', None, False)

    @property
    def state(self) -> Optional[str]:
        return self._get('state', None, False)

    @property
    def wake_count(self) -> Optional[int]:
        return self._get('wake_count', None, False)

    @property
    def wake_timeout_seconds(self) -> Optional[int]:
        return self._get('wake_timeout_seconds', None, False)



@register
class CreateSessionResponse(Model):
    _fields = {'created': ('created', None, False), 'session_id': ('session_id', None, False)}

    @property
    def created(self) -> Optional[bool]:
        return self._get('created', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)



@register
class ListSessionsResponseSessionsCommands(Model):
    _fields = {'cmd_id': ('cmd_id', None, False), 'command': ('command', None, False), 'cwd': ('cwd', None, False), 'exit_code': ('exit_code', None, False), 'pid': ('pid', None, False), 'running': ('running', None, False), 'session_id': ('session_id', None, False), 'started_at': ('started_at', None, False)}

    @property
    def cmd_id(self) -> Optional[str]:
        return self._get('cmd_id', None, False)

    @property
    def command(self) -> Optional[str]:
        return self._get('command', None, False)

    @property
    def cwd(self) -> Optional[str]:
        return self._get('cwd', None, False)

    @property
    def exit_code(self) -> Optional[int]:
        return self._get('exit_code', None, False)

    @property
    def pid(self) -> Optional[int]:
        return self._get('pid', None, False)

    @property
    def running(self) -> Optional[bool]:
        return self._get('running', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)

    @property
    def started_at(self) -> Optional[float]:
        return self._get('started_at', None, False)



@register
class ListSessionsResponseSessions(Model):
    _fields = {'commands': ('commands', 'ListSessionsResponseSessionsCommands', True), 'session_id': ('session_id', None, False)}

    @property
    def commands(self) -> Optional[List["ListSessionsResponseSessionsCommands"]]:
        return self._get('commands', "ListSessionsResponseSessionsCommands", True)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)



@register
class ListSessionsResponse(Model):
    _fields = {'sessions': ('sessions', 'ListSessionsResponseSessions', True)}

    @property
    def sessions(self) -> Optional[List["ListSessionsResponseSessions"]]:
        return self._get('sessions', "ListSessionsResponseSessions", True)



@register
class DeleteSessionResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'session_id': ('session_id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)



@register
class SessionLogsResponse(Model):
    _fields = {'cmd_id': ('cmd_id', None, False), 'exit_code': ('exit_code', None, False), 'next_offset': ('next_offset', None, False), 'offset': ('offset', None, False), 'running': ('running', None, False), 'session_id': ('session_id', None, False), 'stderr': ('stderr', None, False), 'stdout': ('stdout', None, False)}

    @property
    def cmd_id(self) -> Optional[str]:
        return self._get('cmd_id', None, False)

    @property
    def exit_code(self) -> Optional[int]:
        return self._get('exit_code', None, False)

    @property
    def next_offset(self) -> Optional[int]:
        return self._get('next_offset', None, False)

    @property
    def offset(self) -> Optional[int]:
        return self._get('offset', None, False)

    @property
    def running(self) -> Optional[bool]:
        return self._get('running', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)

    @property
    def stderr(self) -> Optional[str]:
        return self._get('stderr', None, False)

    @property
    def stdout(self) -> Optional[str]:
        return self._get('stdout', None, False)



@register
class SessionExecResponse(Model):
    _fields = {'cmd_id': ('cmd_id', None, False), 'exit_code': ('exit_code', None, False), 'pid': ('pid', None, False), 'running': ('running', None, False), 'session_id': ('session_id', None, False), 'stderr': ('stderr', None, False), 'stdout': ('stdout', None, False)}

    @property
    def cmd_id(self) -> Optional[str]:
        return self._get('cmd_id', None, False)

    @property
    def exit_code(self) -> Optional[int]:
        return self._get('exit_code', None, False)

    @property
    def pid(self) -> Optional[int]:
        return self._get('pid', None, False)

    @property
    def running(self) -> Optional[bool]:
        return self._get('running', None, False)

    @property
    def session_id(self) -> Optional[str]:
        return self._get('session_id', None, False)

    @property
    def stderr(self) -> Optional[str]:
        return self._get('stderr', None, False)

    @property
    def stdout(self) -> Optional[str]:
        return self._get('stdout', None, False)



@register
class CreateSnapshotResponse(Model):
    _fields = {'created_at': ('created_at', None, False), 'name': ('name', None, False), 'names': ('names', None, False), 'project_id': ('project_id', None, False), 'snapshotID': ('snapshot_id', None, False), 'snapshot_id': ('snapshot_id_', None, False), 'source_sandbox_id': ('source_sandbox_id', None, False)}

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def names(self) -> Optional[List[str]]:
        return self._get('names', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def snapshot_id(self) -> Optional[str]:
        return self._get('snapshotID', None, False)

    @property
    def snapshot_id_(self) -> Optional[str]:
        return self._get('snapshot_id', None, False)

    @property
    def source_sandbox_id(self) -> Optional[str]:
        return self._get('source_sandbox_id', None, False)



@register
class GetSandboxSpendingResponse(Model):
    _fields = {'sandbox_id': ('sandbox_id', None, False), 'spending': ('spending', 'SandboxSpendingRow', False)}

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def spending(self) -> Optional["SandboxSpendingRow"]:
        return self._get('spending', "SandboxSpendingRow", False)



@register
class CreateSSHTokenResponse(Model):
    _fields = {'expires_at': ('expires_at', None, False), 'host_key_fingerprint': ('host_key_fingerprint', None, False), 'id': ('id', None, False), 'proxy_command': ('proxy_command', None, False), 'sandbox_id': ('sandbox_id', None, False), 'ssh_command': ('ssh_command', None, False), 'ssh_config_snippet': ('ssh_config_snippet', None, False), 'token': ('token', None, False), 'websocket_url': ('websocket_url', None, False)}

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def host_key_fingerprint(self) -> Optional[str]:
        return self._get('host_key_fingerprint', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def proxy_command(self) -> Optional[str]:
        return self._get('proxy_command', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def ssh_command(self) -> Optional[str]:
        return self._get('ssh_command', None, False)

    @property
    def ssh_config_snippet(self) -> Optional[str]:
        return self._get('ssh_config_snippet', None, False)

    @property
    def token(self) -> Optional[str]:
        return self._get('token', None, False)

    @property
    def websocket_url(self) -> Optional[str]:
        return self._get('websocket_url', None, False)



@register
class ListSSHTokensResponse(Model):
    _fields = {'sandbox_id': ('sandbox_id', None, False), 'tokens': ('tokens', 'SSHToken', True)}

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def tokens(self) -> Optional[List["SSHToken"]]:
        return self._get('tokens', "SSHToken", True)



@register
class RevokeSSHTokenResponse(Model):
    _fields = {'revoked': ('revoked', None, False), 'token_id': ('token_id', None, False)}

    @property
    def revoked(self) -> Optional[bool]:
        return self._get('revoked', None, False)

    @property
    def token_id(self) -> Optional[str]:
        return self._get('token_id', None, False)



@register
class StandbySandboxResponse(Model):
    _fields = {'policy': ('policy', 'ScaleToZeroPolicy', False), 'sandbox_id': ('sandbox_id', None, False), 'state': ('state', None, False)}

    @property
    def policy(self) -> Optional["ScaleToZeroPolicy"]:
        return self._get('policy', "ScaleToZeroPolicy", False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def state(self) -> Optional[str]:
        return self._get('state', None, False)



@register
class GetSandboxTimelineResponse(Model):
    _fields = {'checkpoints': ('checkpoints', 'CheckpointRecord', True), 'edges': ('edges', None, False), 'nodes': ('nodes', None, False), 'root_sandbox_id': ('root_sandbox_id', None, False), 'sandbox_id': ('sandbox_id', None, False)}

    @property
    def checkpoints(self) -> Optional[List["CheckpointRecord"]]:
        return self._get('checkpoints', "CheckpointRecord", True)

    @property
    def edges(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('edges', None, False)

    @property
    def nodes(self) -> Optional[List[Dict[str, Any]]]:
        return self._get('nodes', None, False)

    @property
    def root_sandbox_id(self) -> Optional[str]:
        return self._get('root_sandbox_id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)



@register
class GetSandboxTracesResponse(Model):
    _fields = {'count': ('count', None, False), 'sandbox_id': ('sandbox_id', None, False), 'traces': ('traces', 'SandboxTraceRow', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def traces(self) -> Optional[List["SandboxTraceRow"]]:
        return self._get('traces', "SandboxTraceRow", True)



@register
class CreateTunnelResponse(Model):
    _fields = {'cli_command': ('cli_command', None, False), 'direct_websocket_url': ('direct_websocket_url', None, False), 'expires_at': ('expires_at', None, False), 'port': ('port', None, False), 'protocol': ('protocol', None, False), 'sandbox_id': ('sandbox_id', None, False), 'token': ('token', None, False), 'url': ('url', None, False), 'websocket_url': ('websocket_url', None, False)}

    @property
    def cli_command(self) -> Optional[str]:
        return self._get('cli_command', None, False)

    @property
    def direct_websocket_url(self) -> Optional[str]:
        return self._get('direct_websocket_url', None, False)

    @property
    def expires_at(self) -> Optional[str]:
        return self._get('expires_at', None, False)

    @property
    def port(self) -> Optional[int]:
        return self._get('port', None, False)

    @property
    def protocol(self) -> Optional[str]:
        return self._get('protocol', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def token(self) -> Optional[str]:
        return self._get('token', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def websocket_url(self) -> Optional[str]:
        return self._get('websocket_url', None, False)



@register
class ListActiveTunnelsResponse(Model):
    _fields = {'count': ('count', None, False), 'sandbox_id': ('sandbox_id', None, False), 'tunnels': ('tunnels', 'ActiveTunnelView', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def tunnels(self) -> Optional[List["ActiveTunnelView"]]:
        return self._get('tunnels', "ActiveTunnelView", True)



@register
class CloseActiveTunnelResponse(Model):
    _fields = {'closed': ('closed', None, False), 'sandbox_id': ('sandbox_id', None, False), 'tunnel_id': ('tunnel_id', None, False)}

    @property
    def closed(self) -> Optional[bool]:
        return self._get('closed', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def tunnel_id(self) -> Optional[str]:
        return self._get('tunnel_id', None, False)



@register
class UpdateSandboxResponse(Model):
    _fields = {'active_backend': ('active_backend', None, False), 'boot_hooks': ('boot_hooks', None, False), 'id': ('id', None, False), 'sandbox_id': ('sandbox_id', None, False), 'status': ('status', None, False), 'template': ('template', None, False), 'workspace_path': ('workspace_path', None, False)}

    @property
    def active_backend(self) -> Optional[str]:
        return self._get('active_backend', None, False)

    @property
    def boot_hooks(self) -> Optional[Dict[str, Any]]:
        return self._get('boot_hooks', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandbox_id', None, False)

    @property
    def status(self) -> Optional[str]:
        return self._get('status', None, False)

    @property
    def template(self) -> Optional[str]:
        return self._get('template', None, False)

    @property
    def workspace_path(self) -> Optional[str]:
        return self._get('workspace_path', None, False)



@register
class BraveSearchResponseDiscussionsResultsData(Model):
    _fields = {'forum_name': ('forum_name', None, False), 'num_answers': ('num_answers', None, False), 'question': ('question', None, False), 'score': ('score', None, False), 'title': ('title', None, False), 'top_comment': ('top_comment', None, False)}

    @property
    def forum_name(self) -> Optional[str]:
        return self._get('forum_name', None, False)

    @property
    def num_answers(self) -> Optional[int]:
        return self._get('num_answers', None, False)

    @property
    def question(self) -> Optional[str]:
        return self._get('question', None, False)

    @property
    def score(self) -> Optional[str]:
        return self._get('score', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def top_comment(self) -> Optional[str]:
        return self._get('top_comment', None, False)



@register
class BraveSearchResponseDiscussionsResultsMetaUrl(Model):
    _fields = {'favicon': ('favicon', None, False), 'hostname': ('hostname', None, False), 'netloc': ('netloc', None, False), 'path': ('path', None, False), 'scheme': ('scheme', None, False)}

    @property
    def favicon(self) -> Optional[str]:
        return self._get('favicon', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def netloc(self) -> Optional[str]:
        return self._get('netloc', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def scheme(self) -> Optional[str]:
        return self._get('scheme', None, False)



@register
class BraveSearchResponseDiscussionsResults(Model):
    _fields = {'age': ('age', None, False), 'data': ('data', 'BraveSearchResponseDiscussionsResultsData', False), 'description': ('description', None, False), 'family_friendly': ('family_friendly', None, False), 'fetched_content_timestamp': ('fetched_content_timestamp', None, False), 'is_live': ('is_live', None, False), 'is_source_both': ('is_source_both', None, False), 'is_source_local': ('is_source_local', None, False), 'language': ('language', None, False), 'meta_url': ('meta_url', 'BraveSearchResponseDiscussionsResultsMetaUrl', False), 'subtype': ('subtype', None, False), 'title': ('title', None, False), 'type': ('type', None, False), 'url': ('url', None, False)}

    @property
    def age(self) -> Optional[str]:
        return self._get('age', None, False)

    @property
    def data(self) -> Optional["BraveSearchResponseDiscussionsResultsData"]:
        return self._get('data', "BraveSearchResponseDiscussionsResultsData", False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def family_friendly(self) -> Optional[bool]:
        return self._get('family_friendly', None, False)

    @property
    def fetched_content_timestamp(self) -> Optional[int]:
        return self._get('fetched_content_timestamp', None, False)

    @property
    def is_live(self) -> Optional[bool]:
        return self._get('is_live', None, False)

    @property
    def is_source_both(self) -> Optional[bool]:
        return self._get('is_source_both', None, False)

    @property
    def is_source_local(self) -> Optional[bool]:
        return self._get('is_source_local', None, False)

    @property
    def language(self) -> Optional[str]:
        return self._get('language', None, False)

    @property
    def meta_url(self) -> Optional["BraveSearchResponseDiscussionsResultsMetaUrl"]:
        return self._get('meta_url', "BraveSearchResponseDiscussionsResultsMetaUrl", False)

    @property
    def subtype(self) -> Optional[str]:
        return self._get('subtype', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchResponseDiscussions(Model):
    _fields = {'mutated_by_goggles': ('mutated_by_goggles', None, False), 'results': ('results', 'BraveSearchResponseDiscussionsResults', True), 'type': ('type', None, False)}

    @property
    def mutated_by_goggles(self) -> Optional[bool]:
        return self._get('mutated_by_goggles', None, False)

    @property
    def results(self) -> Optional[List["BraveSearchResponseDiscussionsResults"]]:
        return self._get('results', "BraveSearchResponseDiscussionsResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchResponseFaqResultsMetaUrl(Model):
    _fields = {'favicon': ('favicon', None, False), 'hostname': ('hostname', None, False), 'netloc': ('netloc', None, False), 'path': ('path', None, False), 'scheme': ('scheme', None, False)}

    @property
    def favicon(self) -> Optional[str]:
        return self._get('favicon', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def netloc(self) -> Optional[str]:
        return self._get('netloc', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def scheme(self) -> Optional[str]:
        return self._get('scheme', None, False)



@register
class BraveSearchResponseFaqResults(Model):
    _fields = {'answer': ('answer', None, False), 'meta_url': ('meta_url', 'BraveSearchResponseFaqResultsMetaUrl', False), 'question': ('question', None, False), 'title': ('title', None, False), 'url': ('url', None, False)}

    @property
    def answer(self) -> Optional[str]:
        return self._get('answer', None, False)

    @property
    def meta_url(self) -> Optional["BraveSearchResponseFaqResultsMetaUrl"]:
        return self._get('meta_url', "BraveSearchResponseFaqResultsMetaUrl", False)

    @property
    def question(self) -> Optional[str]:
        return self._get('question', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchResponseFaq(Model):
    _fields = {'results': ('results', 'BraveSearchResponseFaqResults', True), 'type': ('type', None, False)}

    @property
    def results(self) -> Optional[List["BraveSearchResponseFaqResults"]]:
        return self._get('results', "BraveSearchResponseFaqResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchResponseInfoboxResultsImages(Model):
    _fields = {'alt': ('alt', None, False), 'logo': ('logo', None, False), 'original': ('original', None, False), 'src': ('src', None, False)}

    @property
    def alt(self) -> Optional[str]:
        return self._get('alt', None, False)

    @property
    def logo(self) -> Optional[bool]:
        return self._get('logo', None, False)

    @property
    def original(self) -> Optional[str]:
        return self._get('original', None, False)

    @property
    def src(self) -> Optional[str]:
        return self._get('src', None, False)



@register
class BraveSearchResponseInfoboxResultsProfiles(Model):
    _fields = {'img': ('img', None, False), 'long_name': ('long_name', None, False), 'name': ('name', None, False), 'url': ('url', None, False)}

    @property
    def img(self) -> Optional[str]:
        return self._get('img', None, False)

    @property
    def long_name(self) -> Optional[str]:
        return self._get('long_name', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchResponseInfoboxResultsProviders(Model):
    _fields = {'img': ('img', None, False), 'name': ('name', None, False), 'type': ('type', None, False), 'url': ('url', None, False)}

    @property
    def img(self) -> Optional[str]:
        return self._get('img', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchResponseInfoboxResults(Model):
    _fields = {'attributes': ('attributes', None, False), 'description': ('description', None, False), 'family_friendly': ('family_friendly', None, False), 'found_in_urls': ('found_in_urls', None, False), 'images': ('images', 'BraveSearchResponseInfoboxResultsImages', True), 'is_source_both': ('is_source_both', None, False), 'is_source_local': ('is_source_local', None, False), 'label': ('label', None, False), 'long_desc': ('long_desc', None, False), 'position': ('position', None, False), 'profiles': ('profiles', 'BraveSearchResponseInfoboxResultsProfiles', True), 'providers': ('providers', 'BraveSearchResponseInfoboxResultsProviders', True), 'ratings': ('ratings', None, False), 'subtype': ('subtype', None, False), 'title': ('title', None, False), 'type': ('type', None, False), 'url': ('url', None, False), 'website_url': ('website_url', None, False)}

    @property
    def attributes(self) -> Optional[List[List[str]]]:
        return self._get('attributes', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def family_friendly(self) -> Optional[bool]:
        return self._get('family_friendly', None, False)

    @property
    def found_in_urls(self) -> Optional[List[str]]:
        return self._get('found_in_urls', None, False)

    @property
    def images(self) -> Optional[List["BraveSearchResponseInfoboxResultsImages"]]:
        return self._get('images', "BraveSearchResponseInfoboxResultsImages", True)

    @property
    def is_source_both(self) -> Optional[bool]:
        return self._get('is_source_both', None, False)

    @property
    def is_source_local(self) -> Optional[bool]:
        return self._get('is_source_local', None, False)

    @property
    def label(self) -> Optional[str]:
        return self._get('label', None, False)

    @property
    def long_desc(self) -> Optional[str]:
        return self._get('long_desc', None, False)

    @property
    def position(self) -> Optional[int]:
        return self._get('position', None, False)

    @property
    def profiles(self) -> Optional[List["BraveSearchResponseInfoboxResultsProfiles"]]:
        return self._get('profiles', "BraveSearchResponseInfoboxResultsProfiles", True)

    @property
    def providers(self) -> Optional[List["BraveSearchResponseInfoboxResultsProviders"]]:
        return self._get('providers', "BraveSearchResponseInfoboxResultsProviders", True)

    @property
    def ratings(self) -> Optional[List[Any]]:
        return self._get('ratings', None, False)

    @property
    def subtype(self) -> Optional[str]:
        return self._get('subtype', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def website_url(self) -> Optional[str]:
        return self._get('website_url', None, False)



@register
class BraveSearchResponseInfobox(Model):
    _fields = {'results': ('results', 'BraveSearchResponseInfoboxResults', True), 'type': ('type', None, False)}

    @property
    def results(self) -> Optional[List["BraveSearchResponseInfoboxResults"]]:
        return self._get('results', "BraveSearchResponseInfoboxResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchResponseMixedMain(Model):
    _fields = {'all': ('all', None, False), 'index': ('index', None, False), 'type': ('type', None, False)}

    @property
    def all(self) -> Optional[bool]:
        return self._get('all', None, False)

    @property
    def index(self) -> Optional[int]:
        return self._get('index', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchResponseMixed(Model):
    _fields = {'main': ('main', 'BraveSearchResponseMixedMain', True), 'side': ('side', None, False), 'top': ('top', None, False), 'type': ('type', None, False)}

    @property
    def main(self) -> Optional[List["BraveSearchResponseMixedMain"]]:
        return self._get('main', "BraveSearchResponseMixedMain", True)

    @property
    def side(self) -> Optional[List[Any]]:
        return self._get('side', None, False)

    @property
    def top(self) -> Optional[List[Any]]:
        return self._get('top', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchResponseQuery(Model):
    _fields = {'bad_results': ('bad_results', None, False), 'city': ('city', None, False), 'country': ('country', None, False), 'header_country': ('header_country', None, False), 'is_navigational': ('is_navigational', None, False), 'is_news_breaking': ('is_news_breaking', None, False), 'more_results_available': ('more_results_available', None, False), 'original': ('original', None, False), 'postal_code': ('postal_code', None, False), 'related_queries': ('related_queries', None, False), 'should_fallback': ('should_fallback', None, False), 'show_strict_warning': ('show_strict_warning', None, False), 'spellcheck_off': ('spellcheck_off', None, False), 'state': ('state', None, False)}

    @property
    def bad_results(self) -> Optional[bool]:
        return self._get('bad_results', None, False)

    @property
    def city(self) -> Optional[str]:
        return self._get('city', None, False)

    @property
    def country(self) -> Optional[str]:
        return self._get('country', None, False)

    @property
    def header_country(self) -> Optional[str]:
        return self._get('header_country', None, False)

    @property
    def is_navigational(self) -> Optional[bool]:
        return self._get('is_navigational', None, False)

    @property
    def is_news_breaking(self) -> Optional[bool]:
        return self._get('is_news_breaking', None, False)

    @property
    def more_results_available(self) -> Optional[bool]:
        return self._get('more_results_available', None, False)

    @property
    def original(self) -> Optional[str]:
        return self._get('original', None, False)

    @property
    def postal_code(self) -> Optional[str]:
        return self._get('postal_code', None, False)

    @property
    def related_queries(self) -> Optional[List[str]]:
        return self._get('related_queries', None, False)

    @property
    def should_fallback(self) -> Optional[bool]:
        return self._get('should_fallback', None, False)

    @property
    def show_strict_warning(self) -> Optional[bool]:
        return self._get('show_strict_warning', None, False)

    @property
    def spellcheck_off(self) -> Optional[bool]:
        return self._get('spellcheck_off', None, False)

    @property
    def state(self) -> Optional[str]:
        return self._get('state', None, False)



@register
class BraveSearchResponseVideosResultsMetaUrl(Model):
    _fields = {'favicon': ('favicon', None, False), 'hostname': ('hostname', None, False), 'netloc': ('netloc', None, False), 'path': ('path', None, False), 'scheme': ('scheme', None, False)}

    @property
    def favicon(self) -> Optional[str]:
        return self._get('favicon', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def netloc(self) -> Optional[str]:
        return self._get('netloc', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def scheme(self) -> Optional[str]:
        return self._get('scheme', None, False)



@register
class BraveSearchResponseVideosResultsThumbnail(Model):
    _fields = {'original': ('original', None, False), 'src': ('src', None, False)}

    @property
    def original(self) -> Optional[str]:
        return self._get('original', None, False)

    @property
    def src(self) -> Optional[str]:
        return self._get('src', None, False)



@register
class BraveSearchResponseVideosResultsVideo(Model):
    _fields = {'creator': ('creator', None, False), 'duration': ('duration', None, False), 'publisher': ('publisher', None, False)}

    @property
    def creator(self) -> Optional[str]:
        return self._get('creator', None, False)

    @property
    def duration(self) -> Optional[str]:
        return self._get('duration', None, False)

    @property
    def publisher(self) -> Optional[str]:
        return self._get('publisher', None, False)



@register
class BraveSearchResponseVideosResults(Model):
    _fields = {'age': ('age', None, False), 'description': ('description', None, False), 'fetched_content_timestamp': ('fetched_content_timestamp', None, False), 'meta_url': ('meta_url', 'BraveSearchResponseVideosResultsMetaUrl', False), 'page_age': ('page_age', None, False), 'thumbnail': ('thumbnail', 'BraveSearchResponseVideosResultsThumbnail', False), 'title': ('title', None, False), 'type': ('type', None, False), 'url': ('url', None, False), 'video': ('video', 'BraveSearchResponseVideosResultsVideo', False)}

    @property
    def age(self) -> Optional[str]:
        return self._get('age', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def fetched_content_timestamp(self) -> Optional[int]:
        return self._get('fetched_content_timestamp', None, False)

    @property
    def meta_url(self) -> Optional["BraveSearchResponseVideosResultsMetaUrl"]:
        return self._get('meta_url', "BraveSearchResponseVideosResultsMetaUrl", False)

    @property
    def page_age(self) -> Optional[str]:
        return self._get('page_age', None, False)

    @property
    def thumbnail(self) -> Optional["BraveSearchResponseVideosResultsThumbnail"]:
        return self._get('thumbnail', "BraveSearchResponseVideosResultsThumbnail", False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def video(self) -> Optional["BraveSearchResponseVideosResultsVideo"]:
        return self._get('video', "BraveSearchResponseVideosResultsVideo", False)



@register
class BraveSearchResponseVideos(Model):
    _fields = {'mutated_by_goggles': ('mutated_by_goggles', None, False), 'results': ('results', 'BraveSearchResponseVideosResults', True), 'type': ('type', None, False)}

    @property
    def mutated_by_goggles(self) -> Optional[bool]:
        return self._get('mutated_by_goggles', None, False)

    @property
    def results(self) -> Optional[List["BraveSearchResponseVideosResults"]]:
        return self._get('results', "BraveSearchResponseVideosResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchResponseWebResultsArticleAuthor(Model):
    _fields = {'name': ('name', None, False), 'type': ('type', None, False), 'url': ('url', None, False)}

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchResponseWebResultsArticlePublisherThumbnail(Model):
    _fields = {'original': ('original', None, False), 'src': ('src', None, False)}

    @property
    def original(self) -> Optional[str]:
        return self._get('original', None, False)

    @property
    def src(self) -> Optional[str]:
        return self._get('src', None, False)



@register
class BraveSearchResponseWebResultsArticlePublisher(Model):
    _fields = {'name': ('name', None, False), 'thumbnail': ('thumbnail', 'BraveSearchResponseWebResultsArticlePublisherThumbnail', False), 'type': ('type', None, False), 'url': ('url', None, False)}

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def thumbnail(self) -> Optional["BraveSearchResponseWebResultsArticlePublisherThumbnail"]:
        return self._get('thumbnail', "BraveSearchResponseWebResultsArticlePublisherThumbnail", False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchResponseWebResultsArticle(Model):
    _fields = {'author': ('author', 'BraveSearchResponseWebResultsArticleAuthor', True), 'date': ('date', None, False), 'publisher': ('publisher', 'BraveSearchResponseWebResultsArticlePublisher', False)}

    @property
    def author(self) -> Optional[List["BraveSearchResponseWebResultsArticleAuthor"]]:
        return self._get('author', "BraveSearchResponseWebResultsArticleAuthor", True)

    @property
    def date(self) -> Optional[str]:
        return self._get('date', None, False)

    @property
    def publisher(self) -> Optional["BraveSearchResponseWebResultsArticlePublisher"]:
        return self._get('publisher', "BraveSearchResponseWebResultsArticlePublisher", False)



@register
class BraveSearchResponseWebResultsFaqItemsMetaUrl(Model):
    _fields = {'favicon': ('favicon', None, False), 'hostname': ('hostname', None, False), 'netloc': ('netloc', None, False), 'path': ('path', None, False), 'scheme': ('scheme', None, False)}

    @property
    def favicon(self) -> Optional[str]:
        return self._get('favicon', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def netloc(self) -> Optional[str]:
        return self._get('netloc', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def scheme(self) -> Optional[str]:
        return self._get('scheme', None, False)



@register
class BraveSearchResponseWebResultsFaqItems(Model):
    _fields = {'answer': ('answer', None, False), 'meta_url': ('meta_url', 'BraveSearchResponseWebResultsFaqItemsMetaUrl', False), 'question': ('question', None, False), 'title': ('title', None, False), 'url': ('url', None, False)}

    @property
    def answer(self) -> Optional[str]:
        return self._get('answer', None, False)

    @property
    def meta_url(self) -> Optional["BraveSearchResponseWebResultsFaqItemsMetaUrl"]:
        return self._get('meta_url', "BraveSearchResponseWebResultsFaqItemsMetaUrl", False)

    @property
    def question(self) -> Optional[str]:
        return self._get('question', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchResponseWebResultsFaq(Model):
    _fields = {'items': ('items_', 'BraveSearchResponseWebResultsFaqItems', True)}

    @property
    def items_(self) -> Optional[List["BraveSearchResponseWebResultsFaqItems"]]:
        return self._get('items', "BraveSearchResponseWebResultsFaqItems", True)



@register
class BraveSearchResponseWebResultsMetaUrl(Model):
    _fields = {'favicon': ('favicon', None, False), 'hostname': ('hostname', None, False), 'netloc': ('netloc', None, False), 'path': ('path', None, False), 'scheme': ('scheme', None, False)}

    @property
    def favicon(self) -> Optional[str]:
        return self._get('favicon', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def netloc(self) -> Optional[str]:
        return self._get('netloc', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def scheme(self) -> Optional[str]:
        return self._get('scheme', None, False)



@register
class BraveSearchResponseWebResultsOrganization(Model):
    _fields = {'contact_points': ('contact_points', None, False), 'name': ('name', None, False), 'type': ('type', None, False)}

    @property
    def contact_points(self) -> Optional[List[Any]]:
        return self._get('contact_points', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchResponseWebResultsProfile(Model):
    _fields = {'img': ('img', None, False), 'long_name': ('long_name', None, False), 'name': ('name', None, False), 'url': ('url', None, False)}

    @property
    def img(self) -> Optional[str]:
        return self._get('img', None, False)

    @property
    def long_name(self) -> Optional[str]:
        return self._get('long_name', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchResponseWebResultsThumbnail(Model):
    _fields = {'logo': ('logo', None, False), 'original': ('original', None, False), 'src': ('src', None, False)}

    @property
    def logo(self) -> Optional[bool]:
        return self._get('logo', None, False)

    @property
    def original(self) -> Optional[str]:
        return self._get('original', None, False)

    @property
    def src(self) -> Optional[str]:
        return self._get('src', None, False)



@register
class BraveSearchResponseWebResults(Model):
    _fields = {'age': ('age', None, False), 'article': ('article', 'BraveSearchResponseWebResultsArticle', False), 'description': ('description', None, False), 'extra_snippets': ('extra_snippets', None, False), 'family_friendly': ('family_friendly', None, False), 'faq': ('faq', 'BraveSearchResponseWebResultsFaq', False), 'is_live': ('is_live', None, False), 'is_source_both': ('is_source_both', None, False), 'is_source_local': ('is_source_local', None, False), 'language': ('language', None, False), 'meta_url': ('meta_url', 'BraveSearchResponseWebResultsMetaUrl', False), 'organization': ('organization', 'BraveSearchResponseWebResultsOrganization', False), 'page_age': ('page_age', None, False), 'profile': ('profile', 'BraveSearchResponseWebResultsProfile', False), 'subtype': ('subtype', None, False), 'thumbnail': ('thumbnail', 'BraveSearchResponseWebResultsThumbnail', False), 'title': ('title', None, False), 'type': ('type', None, False), 'url': ('url', None, False)}

    @property
    def age(self) -> Optional[str]:
        return self._get('age', None, False)

    @property
    def article(self) -> Optional["BraveSearchResponseWebResultsArticle"]:
        return self._get('article', "BraveSearchResponseWebResultsArticle", False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def extra_snippets(self) -> Optional[List[str]]:
        return self._get('extra_snippets', None, False)

    @property
    def family_friendly(self) -> Optional[bool]:
        return self._get('family_friendly', None, False)

    @property
    def faq(self) -> Optional["BraveSearchResponseWebResultsFaq"]:
        return self._get('faq', "BraveSearchResponseWebResultsFaq", False)

    @property
    def is_live(self) -> Optional[bool]:
        return self._get('is_live', None, False)

    @property
    def is_source_both(self) -> Optional[bool]:
        return self._get('is_source_both', None, False)

    @property
    def is_source_local(self) -> Optional[bool]:
        return self._get('is_source_local', None, False)

    @property
    def language(self) -> Optional[str]:
        return self._get('language', None, False)

    @property
    def meta_url(self) -> Optional["BraveSearchResponseWebResultsMetaUrl"]:
        return self._get('meta_url', "BraveSearchResponseWebResultsMetaUrl", False)

    @property
    def organization(self) -> Optional["BraveSearchResponseWebResultsOrganization"]:
        return self._get('organization', "BraveSearchResponseWebResultsOrganization", False)

    @property
    def page_age(self) -> Optional[str]:
        return self._get('page_age', None, False)

    @property
    def profile(self) -> Optional["BraveSearchResponseWebResultsProfile"]:
        return self._get('profile', "BraveSearchResponseWebResultsProfile", False)

    @property
    def subtype(self) -> Optional[str]:
        return self._get('subtype', None, False)

    @property
    def thumbnail(self) -> Optional["BraveSearchResponseWebResultsThumbnail"]:
        return self._get('thumbnail', "BraveSearchResponseWebResultsThumbnail", False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchResponseWeb(Model):
    _fields = {'family_friendly': ('family_friendly', None, False), 'results': ('results', 'BraveSearchResponseWebResults', True), 'type': ('type', None, False)}

    @property
    def family_friendly(self) -> Optional[bool]:
        return self._get('family_friendly', None, False)

    @property
    def results(self) -> Optional[List["BraveSearchResponseWebResults"]]:
        return self._get('results', "BraveSearchResponseWebResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchResponse(Model):
    _fields = {'discussions': ('discussions', 'BraveSearchResponseDiscussions', False), 'faq': ('faq', 'BraveSearchResponseFaq', False), 'infobox': ('infobox', 'BraveSearchResponseInfobox', False), 'mixed': ('mixed', 'BraveSearchResponseMixed', False), 'query': ('query', 'BraveSearchResponseQuery', False), 'type': ('type', None, False), 'videos': ('videos', 'BraveSearchResponseVideos', False), 'web': ('web', 'BraveSearchResponseWeb', False)}

    @property
    def discussions(self) -> Optional["BraveSearchResponseDiscussions"]:
        return self._get('discussions', "BraveSearchResponseDiscussions", False)

    @property
    def faq(self) -> Optional["BraveSearchResponseFaq"]:
        return self._get('faq', "BraveSearchResponseFaq", False)

    @property
    def infobox(self) -> Optional["BraveSearchResponseInfobox"]:
        return self._get('infobox', "BraveSearchResponseInfobox", False)

    @property
    def mixed(self) -> Optional["BraveSearchResponseMixed"]:
        return self._get('mixed', "BraveSearchResponseMixed", False)

    @property
    def query(self) -> Optional["BraveSearchResponseQuery"]:
        return self._get('query', "BraveSearchResponseQuery", False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def videos(self) -> Optional["BraveSearchResponseVideos"]:
        return self._get('videos', "BraveSearchResponseVideos", False)

    @property
    def web(self) -> Optional["BraveSearchResponseWeb"]:
        return self._get('web', "BraveSearchResponseWeb", False)



@register
class BraveSearchPostResponseDiscussionsResultsData(Model):
    _fields = {'forum_name': ('forum_name', None, False), 'num_answers': ('num_answers', None, False), 'question': ('question', None, False), 'score': ('score', None, False), 'title': ('title', None, False), 'top_comment': ('top_comment', None, False)}

    @property
    def forum_name(self) -> Optional[str]:
        return self._get('forum_name', None, False)

    @property
    def num_answers(self) -> Optional[int]:
        return self._get('num_answers', None, False)

    @property
    def question(self) -> Optional[str]:
        return self._get('question', None, False)

    @property
    def score(self) -> Optional[str]:
        return self._get('score', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def top_comment(self) -> Optional[str]:
        return self._get('top_comment', None, False)



@register
class BraveSearchPostResponseDiscussionsResultsMetaUrl(Model):
    _fields = {'favicon': ('favicon', None, False), 'hostname': ('hostname', None, False), 'netloc': ('netloc', None, False), 'path': ('path', None, False), 'scheme': ('scheme', None, False)}

    @property
    def favicon(self) -> Optional[str]:
        return self._get('favicon', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def netloc(self) -> Optional[str]:
        return self._get('netloc', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def scheme(self) -> Optional[str]:
        return self._get('scheme', None, False)



@register
class BraveSearchPostResponseDiscussionsResults(Model):
    _fields = {'age': ('age', None, False), 'data': ('data', 'BraveSearchPostResponseDiscussionsResultsData', False), 'description': ('description', None, False), 'family_friendly': ('family_friendly', None, False), 'fetched_content_timestamp': ('fetched_content_timestamp', None, False), 'is_live': ('is_live', None, False), 'is_source_both': ('is_source_both', None, False), 'is_source_local': ('is_source_local', None, False), 'language': ('language', None, False), 'meta_url': ('meta_url', 'BraveSearchPostResponseDiscussionsResultsMetaUrl', False), 'subtype': ('subtype', None, False), 'title': ('title', None, False), 'type': ('type', None, False), 'url': ('url', None, False)}

    @property
    def age(self) -> Optional[str]:
        return self._get('age', None, False)

    @property
    def data(self) -> Optional["BraveSearchPostResponseDiscussionsResultsData"]:
        return self._get('data', "BraveSearchPostResponseDiscussionsResultsData", False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def family_friendly(self) -> Optional[bool]:
        return self._get('family_friendly', None, False)

    @property
    def fetched_content_timestamp(self) -> Optional[int]:
        return self._get('fetched_content_timestamp', None, False)

    @property
    def is_live(self) -> Optional[bool]:
        return self._get('is_live', None, False)

    @property
    def is_source_both(self) -> Optional[bool]:
        return self._get('is_source_both', None, False)

    @property
    def is_source_local(self) -> Optional[bool]:
        return self._get('is_source_local', None, False)

    @property
    def language(self) -> Optional[str]:
        return self._get('language', None, False)

    @property
    def meta_url(self) -> Optional["BraveSearchPostResponseDiscussionsResultsMetaUrl"]:
        return self._get('meta_url', "BraveSearchPostResponseDiscussionsResultsMetaUrl", False)

    @property
    def subtype(self) -> Optional[str]:
        return self._get('subtype', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchPostResponseDiscussions(Model):
    _fields = {'mutated_by_goggles': ('mutated_by_goggles', None, False), 'results': ('results', 'BraveSearchPostResponseDiscussionsResults', True), 'type': ('type', None, False)}

    @property
    def mutated_by_goggles(self) -> Optional[bool]:
        return self._get('mutated_by_goggles', None, False)

    @property
    def results(self) -> Optional[List["BraveSearchPostResponseDiscussionsResults"]]:
        return self._get('results', "BraveSearchPostResponseDiscussionsResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchPostResponseFaqResultsMetaUrl(Model):
    _fields = {'favicon': ('favicon', None, False), 'hostname': ('hostname', None, False), 'netloc': ('netloc', None, False), 'path': ('path', None, False), 'scheme': ('scheme', None, False)}

    @property
    def favicon(self) -> Optional[str]:
        return self._get('favicon', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def netloc(self) -> Optional[str]:
        return self._get('netloc', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def scheme(self) -> Optional[str]:
        return self._get('scheme', None, False)



@register
class BraveSearchPostResponseFaqResults(Model):
    _fields = {'answer': ('answer', None, False), 'meta_url': ('meta_url', 'BraveSearchPostResponseFaqResultsMetaUrl', False), 'question': ('question', None, False), 'title': ('title', None, False), 'url': ('url', None, False)}

    @property
    def answer(self) -> Optional[str]:
        return self._get('answer', None, False)

    @property
    def meta_url(self) -> Optional["BraveSearchPostResponseFaqResultsMetaUrl"]:
        return self._get('meta_url', "BraveSearchPostResponseFaqResultsMetaUrl", False)

    @property
    def question(self) -> Optional[str]:
        return self._get('question', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchPostResponseFaq(Model):
    _fields = {'results': ('results', 'BraveSearchPostResponseFaqResults', True), 'type': ('type', None, False)}

    @property
    def results(self) -> Optional[List["BraveSearchPostResponseFaqResults"]]:
        return self._get('results', "BraveSearchPostResponseFaqResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchPostResponseInfoboxResultsImages(Model):
    _fields = {'alt': ('alt', None, False), 'logo': ('logo', None, False), 'original': ('original', None, False), 'src': ('src', None, False)}

    @property
    def alt(self) -> Optional[str]:
        return self._get('alt', None, False)

    @property
    def logo(self) -> Optional[bool]:
        return self._get('logo', None, False)

    @property
    def original(self) -> Optional[str]:
        return self._get('original', None, False)

    @property
    def src(self) -> Optional[str]:
        return self._get('src', None, False)



@register
class BraveSearchPostResponseInfoboxResultsProfiles(Model):
    _fields = {'img': ('img', None, False), 'long_name': ('long_name', None, False), 'name': ('name', None, False), 'url': ('url', None, False)}

    @property
    def img(self) -> Optional[str]:
        return self._get('img', None, False)

    @property
    def long_name(self) -> Optional[str]:
        return self._get('long_name', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchPostResponseInfoboxResultsProviders(Model):
    _fields = {'img': ('img', None, False), 'name': ('name', None, False), 'type': ('type', None, False), 'url': ('url', None, False)}

    @property
    def img(self) -> Optional[str]:
        return self._get('img', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchPostResponseInfoboxResults(Model):
    _fields = {'attributes': ('attributes', None, False), 'description': ('description', None, False), 'family_friendly': ('family_friendly', None, False), 'found_in_urls': ('found_in_urls', None, False), 'images': ('images', 'BraveSearchPostResponseInfoboxResultsImages', True), 'is_source_both': ('is_source_both', None, False), 'is_source_local': ('is_source_local', None, False), 'label': ('label', None, False), 'long_desc': ('long_desc', None, False), 'position': ('position', None, False), 'profiles': ('profiles', 'BraveSearchPostResponseInfoboxResultsProfiles', True), 'providers': ('providers', 'BraveSearchPostResponseInfoboxResultsProviders', True), 'ratings': ('ratings', None, False), 'subtype': ('subtype', None, False), 'title': ('title', None, False), 'type': ('type', None, False), 'url': ('url', None, False), 'website_url': ('website_url', None, False)}

    @property
    def attributes(self) -> Optional[List[List[str]]]:
        return self._get('attributes', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def family_friendly(self) -> Optional[bool]:
        return self._get('family_friendly', None, False)

    @property
    def found_in_urls(self) -> Optional[List[str]]:
        return self._get('found_in_urls', None, False)

    @property
    def images(self) -> Optional[List["BraveSearchPostResponseInfoboxResultsImages"]]:
        return self._get('images', "BraveSearchPostResponseInfoboxResultsImages", True)

    @property
    def is_source_both(self) -> Optional[bool]:
        return self._get('is_source_both', None, False)

    @property
    def is_source_local(self) -> Optional[bool]:
        return self._get('is_source_local', None, False)

    @property
    def label(self) -> Optional[str]:
        return self._get('label', None, False)

    @property
    def long_desc(self) -> Optional[str]:
        return self._get('long_desc', None, False)

    @property
    def position(self) -> Optional[int]:
        return self._get('position', None, False)

    @property
    def profiles(self) -> Optional[List["BraveSearchPostResponseInfoboxResultsProfiles"]]:
        return self._get('profiles', "BraveSearchPostResponseInfoboxResultsProfiles", True)

    @property
    def providers(self) -> Optional[List["BraveSearchPostResponseInfoboxResultsProviders"]]:
        return self._get('providers', "BraveSearchPostResponseInfoboxResultsProviders", True)

    @property
    def ratings(self) -> Optional[List[Any]]:
        return self._get('ratings', None, False)

    @property
    def subtype(self) -> Optional[str]:
        return self._get('subtype', None, False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def website_url(self) -> Optional[str]:
        return self._get('website_url', None, False)



@register
class BraveSearchPostResponseInfobox(Model):
    _fields = {'results': ('results', 'BraveSearchPostResponseInfoboxResults', True), 'type': ('type', None, False)}

    @property
    def results(self) -> Optional[List["BraveSearchPostResponseInfoboxResults"]]:
        return self._get('results', "BraveSearchPostResponseInfoboxResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchPostResponseMixedMain(Model):
    _fields = {'all': ('all', None, False), 'index': ('index', None, False), 'type': ('type', None, False)}

    @property
    def all(self) -> Optional[bool]:
        return self._get('all', None, False)

    @property
    def index(self) -> Optional[int]:
        return self._get('index', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchPostResponseMixed(Model):
    _fields = {'main': ('main', 'BraveSearchPostResponseMixedMain', True), 'side': ('side', None, False), 'top': ('top', None, False), 'type': ('type', None, False)}

    @property
    def main(self) -> Optional[List["BraveSearchPostResponseMixedMain"]]:
        return self._get('main', "BraveSearchPostResponseMixedMain", True)

    @property
    def side(self) -> Optional[List[Any]]:
        return self._get('side', None, False)

    @property
    def top(self) -> Optional[List[Any]]:
        return self._get('top', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchPostResponseQuery(Model):
    _fields = {'bad_results': ('bad_results', None, False), 'city': ('city', None, False), 'country': ('country', None, False), 'header_country': ('header_country', None, False), 'is_navigational': ('is_navigational', None, False), 'is_news_breaking': ('is_news_breaking', None, False), 'more_results_available': ('more_results_available', None, False), 'original': ('original', None, False), 'postal_code': ('postal_code', None, False), 'related_queries': ('related_queries', None, False), 'should_fallback': ('should_fallback', None, False), 'show_strict_warning': ('show_strict_warning', None, False), 'spellcheck_off': ('spellcheck_off', None, False), 'state': ('state', None, False)}

    @property
    def bad_results(self) -> Optional[bool]:
        return self._get('bad_results', None, False)

    @property
    def city(self) -> Optional[str]:
        return self._get('city', None, False)

    @property
    def country(self) -> Optional[str]:
        return self._get('country', None, False)

    @property
    def header_country(self) -> Optional[str]:
        return self._get('header_country', None, False)

    @property
    def is_navigational(self) -> Optional[bool]:
        return self._get('is_navigational', None, False)

    @property
    def is_news_breaking(self) -> Optional[bool]:
        return self._get('is_news_breaking', None, False)

    @property
    def more_results_available(self) -> Optional[bool]:
        return self._get('more_results_available', None, False)

    @property
    def original(self) -> Optional[str]:
        return self._get('original', None, False)

    @property
    def postal_code(self) -> Optional[str]:
        return self._get('postal_code', None, False)

    @property
    def related_queries(self) -> Optional[List[str]]:
        return self._get('related_queries', None, False)

    @property
    def should_fallback(self) -> Optional[bool]:
        return self._get('should_fallback', None, False)

    @property
    def show_strict_warning(self) -> Optional[bool]:
        return self._get('show_strict_warning', None, False)

    @property
    def spellcheck_off(self) -> Optional[bool]:
        return self._get('spellcheck_off', None, False)

    @property
    def state(self) -> Optional[str]:
        return self._get('state', None, False)



@register
class BraveSearchPostResponseVideosResultsMetaUrl(Model):
    _fields = {'favicon': ('favicon', None, False), 'hostname': ('hostname', None, False), 'netloc': ('netloc', None, False), 'path': ('path', None, False), 'scheme': ('scheme', None, False)}

    @property
    def favicon(self) -> Optional[str]:
        return self._get('favicon', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def netloc(self) -> Optional[str]:
        return self._get('netloc', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def scheme(self) -> Optional[str]:
        return self._get('scheme', None, False)



@register
class BraveSearchPostResponseVideosResultsThumbnail(Model):
    _fields = {'original': ('original', None, False), 'src': ('src', None, False)}

    @property
    def original(self) -> Optional[str]:
        return self._get('original', None, False)

    @property
    def src(self) -> Optional[str]:
        return self._get('src', None, False)



@register
class BraveSearchPostResponseVideosResultsVideo(Model):
    _fields = {'creator': ('creator', None, False), 'duration': ('duration', None, False), 'publisher': ('publisher', None, False)}

    @property
    def creator(self) -> Optional[str]:
        return self._get('creator', None, False)

    @property
    def duration(self) -> Optional[str]:
        return self._get('duration', None, False)

    @property
    def publisher(self) -> Optional[str]:
        return self._get('publisher', None, False)



@register
class BraveSearchPostResponseVideosResults(Model):
    _fields = {'age': ('age', None, False), 'description': ('description', None, False), 'fetched_content_timestamp': ('fetched_content_timestamp', None, False), 'meta_url': ('meta_url', 'BraveSearchPostResponseVideosResultsMetaUrl', False), 'page_age': ('page_age', None, False), 'thumbnail': ('thumbnail', 'BraveSearchPostResponseVideosResultsThumbnail', False), 'title': ('title', None, False), 'type': ('type', None, False), 'url': ('url', None, False), 'video': ('video', 'BraveSearchPostResponseVideosResultsVideo', False)}

    @property
    def age(self) -> Optional[str]:
        return self._get('age', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def fetched_content_timestamp(self) -> Optional[int]:
        return self._get('fetched_content_timestamp', None, False)

    @property
    def meta_url(self) -> Optional["BraveSearchPostResponseVideosResultsMetaUrl"]:
        return self._get('meta_url', "BraveSearchPostResponseVideosResultsMetaUrl", False)

    @property
    def page_age(self) -> Optional[str]:
        return self._get('page_age', None, False)

    @property
    def thumbnail(self) -> Optional["BraveSearchPostResponseVideosResultsThumbnail"]:
        return self._get('thumbnail', "BraveSearchPostResponseVideosResultsThumbnail", False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)

    @property
    def video(self) -> Optional["BraveSearchPostResponseVideosResultsVideo"]:
        return self._get('video', "BraveSearchPostResponseVideosResultsVideo", False)



@register
class BraveSearchPostResponseVideos(Model):
    _fields = {'mutated_by_goggles': ('mutated_by_goggles', None, False), 'results': ('results', 'BraveSearchPostResponseVideosResults', True), 'type': ('type', None, False)}

    @property
    def mutated_by_goggles(self) -> Optional[bool]:
        return self._get('mutated_by_goggles', None, False)

    @property
    def results(self) -> Optional[List["BraveSearchPostResponseVideosResults"]]:
        return self._get('results', "BraveSearchPostResponseVideosResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchPostResponseWebResultsMetaUrl(Model):
    _fields = {'favicon': ('favicon', None, False), 'hostname': ('hostname', None, False), 'netloc': ('netloc', None, False), 'path': ('path', None, False), 'scheme': ('scheme', None, False)}

    @property
    def favicon(self) -> Optional[str]:
        return self._get('favicon', None, False)

    @property
    def hostname(self) -> Optional[str]:
        return self._get('hostname', None, False)

    @property
    def netloc(self) -> Optional[str]:
        return self._get('netloc', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)

    @property
    def scheme(self) -> Optional[str]:
        return self._get('scheme', None, False)



@register
class BraveSearchPostResponseWebResultsProfile(Model):
    _fields = {'img': ('img', None, False), 'long_name': ('long_name', None, False), 'name': ('name', None, False), 'url': ('url', None, False)}

    @property
    def img(self) -> Optional[str]:
        return self._get('img', None, False)

    @property
    def long_name(self) -> Optional[str]:
        return self._get('long_name', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchPostResponseWebResultsThumbnail(Model):
    _fields = {'logo': ('logo', None, False), 'original': ('original', None, False), 'src': ('src', None, False)}

    @property
    def logo(self) -> Optional[bool]:
        return self._get('logo', None, False)

    @property
    def original(self) -> Optional[str]:
        return self._get('original', None, False)

    @property
    def src(self) -> Optional[str]:
        return self._get('src', None, False)



@register
class BraveSearchPostResponseWebResults(Model):
    _fields = {'age': ('age', None, False), 'description': ('description', None, False), 'extra_snippets': ('extra_snippets', None, False), 'family_friendly': ('family_friendly', None, False), 'is_live': ('is_live', None, False), 'is_source_both': ('is_source_both', None, False), 'is_source_local': ('is_source_local', None, False), 'language': ('language', None, False), 'meta_url': ('meta_url', 'BraveSearchPostResponseWebResultsMetaUrl', False), 'page_age': ('page_age', None, False), 'profile': ('profile', 'BraveSearchPostResponseWebResultsProfile', False), 'subtype': ('subtype', None, False), 'thumbnail': ('thumbnail', 'BraveSearchPostResponseWebResultsThumbnail', False), 'title': ('title', None, False), 'type': ('type', None, False), 'url': ('url', None, False)}

    @property
    def age(self) -> Optional[str]:
        return self._get('age', None, False)

    @property
    def description(self) -> Optional[str]:
        return self._get('description', None, False)

    @property
    def extra_snippets(self) -> Optional[List[str]]:
        return self._get('extra_snippets', None, False)

    @property
    def family_friendly(self) -> Optional[bool]:
        return self._get('family_friendly', None, False)

    @property
    def is_live(self) -> Optional[bool]:
        return self._get('is_live', None, False)

    @property
    def is_source_both(self) -> Optional[bool]:
        return self._get('is_source_both', None, False)

    @property
    def is_source_local(self) -> Optional[bool]:
        return self._get('is_source_local', None, False)

    @property
    def language(self) -> Optional[str]:
        return self._get('language', None, False)

    @property
    def meta_url(self) -> Optional["BraveSearchPostResponseWebResultsMetaUrl"]:
        return self._get('meta_url', "BraveSearchPostResponseWebResultsMetaUrl", False)

    @property
    def page_age(self) -> Optional[str]:
        return self._get('page_age', None, False)

    @property
    def profile(self) -> Optional["BraveSearchPostResponseWebResultsProfile"]:
        return self._get('profile', "BraveSearchPostResponseWebResultsProfile", False)

    @property
    def subtype(self) -> Optional[str]:
        return self._get('subtype', None, False)

    @property
    def thumbnail(self) -> Optional["BraveSearchPostResponseWebResultsThumbnail"]:
        return self._get('thumbnail', "BraveSearchPostResponseWebResultsThumbnail", False)

    @property
    def title(self) -> Optional[str]:
        return self._get('title', None, False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def url(self) -> Optional[str]:
        return self._get('url', None, False)



@register
class BraveSearchPostResponseWeb(Model):
    _fields = {'family_friendly': ('family_friendly', None, False), 'results': ('results', 'BraveSearchPostResponseWebResults', True), 'type': ('type', None, False)}

    @property
    def family_friendly(self) -> Optional[bool]:
        return self._get('family_friendly', None, False)

    @property
    def results(self) -> Optional[List["BraveSearchPostResponseWebResults"]]:
        return self._get('results', "BraveSearchPostResponseWebResults", True)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)



@register
class BraveSearchPostResponse(Model):
    _fields = {'discussions': ('discussions', 'BraveSearchPostResponseDiscussions', False), 'faq': ('faq', 'BraveSearchPostResponseFaq', False), 'infobox': ('infobox', 'BraveSearchPostResponseInfobox', False), 'mixed': ('mixed', 'BraveSearchPostResponseMixed', False), 'query': ('query', 'BraveSearchPostResponseQuery', False), 'type': ('type', None, False), 'videos': ('videos', 'BraveSearchPostResponseVideos', False), 'web': ('web', 'BraveSearchPostResponseWeb', False)}

    @property
    def discussions(self) -> Optional["BraveSearchPostResponseDiscussions"]:
        return self._get('discussions', "BraveSearchPostResponseDiscussions", False)

    @property
    def faq(self) -> Optional["BraveSearchPostResponseFaq"]:
        return self._get('faq', "BraveSearchPostResponseFaq", False)

    @property
    def infobox(self) -> Optional["BraveSearchPostResponseInfobox"]:
        return self._get('infobox', "BraveSearchPostResponseInfobox", False)

    @property
    def mixed(self) -> Optional["BraveSearchPostResponseMixed"]:
        return self._get('mixed', "BraveSearchPostResponseMixed", False)

    @property
    def query(self) -> Optional["BraveSearchPostResponseQuery"]:
        return self._get('query', "BraveSearchPostResponseQuery", False)

    @property
    def type(self) -> Optional[str]:
        return self._get('type', None, False)

    @property
    def videos(self) -> Optional["BraveSearchPostResponseVideos"]:
        return self._get('videos', "BraveSearchPostResponseVideos", False)

    @property
    def web(self) -> Optional["BraveSearchPostResponseWeb"]:
        return self._get('web', "BraveSearchPostResponseWeb", False)



@register
class ListOrgSecretsResponse(Model):
    _fields = {'quota': ('quota', None, False), 'secrets': ('secrets', 'OrgSecret', True), 'used': ('used', None, False)}

    @property
    def quota(self) -> Optional[int]:
        return self._get('quota', None, False)

    @property
    def secrets(self) -> Optional[List["OrgSecret"]]:
        return self._get('secrets', "OrgSecret", True)

    @property
    def used(self) -> Optional[int]:
        return self._get('used', None, False)



@register
class CreateOrgSecretResponse(Model):
    _fields = {'secret': ('secret', 'OrgSecret', False)}

    @property
    def secret(self) -> Optional["OrgSecret"]:
        return self._get('secret', "OrgSecret", False)



@register
class UpdateOrgSecretResponse(Model):
    _fields = {'secret': ('secret', 'OrgSecret', False)}

    @property
    def secret(self) -> Optional["OrgSecret"]:
        return self._get('secret', "OrgSecret", False)



@register
class DeleteOrgSecretResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'name': ('name', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)



@register
class ListServicesResponse(Model):
    _fields = {'count': ('count', None, False), 'services': ('services', 'ServiceSummary', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def services(self) -> Optional[List["ServiceSummary"]]:
        return self._get('services', "ServiceSummary", True)



@register
class GetOTelSettingsResponse(Model):
    _fields = {'otel': ('otel', 'OTelSettings', False)}

    @property
    def otel(self) -> Optional["OTelSettings"]:
        return self._get('otel', "OTelSettings", False)



@register
class PutOTelSettingsResponse(Model):
    _fields = {'otel': ('otel', 'OTelSettings', False)}

    @property
    def otel(self) -> Optional["OTelSettings"]:
        return self._get('otel', "OTelSettings", False)



@register
class TestOTelSettingsResponse(Model):
    _fields = {'error': ('error', None, False), 'latency_ms': ('latency_ms', None, False), 'reachable': ('reachable', None, False), 'status_code': ('status_code', None, False)}

    @property
    def error(self) -> Optional[str]:
        return self._get('error', None, False)

    @property
    def latency_ms(self) -> Optional[int]:
        return self._get('latency_ms', None, False)

    @property
    def reachable(self) -> Optional[bool]:
        return self._get('reachable', None, False)

    @property
    def status_code(self) -> Optional[int]:
        return self._get('status_code', None, False)



@register
class ListSnapshotsResponse(Model):
    _fields = {'snapshots': ('snapshots', 'SnapshotRecord', True)}

    @property
    def snapshots(self) -> Optional[List["SnapshotRecord"]]:
        return self._get('snapshots', "SnapshotRecord", True)



@register
class SpawnFromSnapshotResponse(Model):
    _fields = {'name': ('name', None, False), 'reused': ('reused', None, False), 'sandboxID': ('sandbox_id', None, False)}

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def reused(self) -> Optional[bool]:
        return self._get('reused', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandboxID', None, False)



@register
class DeleteSnapshotResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'snapshot_id': ('snapshot_id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def snapshot_id(self) -> Optional[str]:
        return self._get('snapshot_id', None, False)



@register
class SpawnSnapshotResponse(Model):
    _fields = {'name': ('name', None, False), 'reused': ('reused', None, False), 'sandboxID': ('sandbox_id', None, False)}

    @property
    def name(self) -> Optional[str]:
        return self._get('name', None, False)

    @property
    def reused(self) -> Optional[bool]:
        return self._get('reused', None, False)

    @property
    def sandbox_id(self) -> Optional[str]:
        return self._get('sandboxID', None, False)



@register
class ListTaskQueuesResponse(Model):
    _fields = {'count': ('count', None, False), 'task_queues': ('task_queues', 'TaskQueueInfo', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def task_queues(self) -> Optional[List["TaskQueueInfo"]]:
        return self._get('task_queues', "TaskQueueInfo", True)



@register
class DeleteTaskQueueResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False), 'workers_cleaned': ('workers_cleaned', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)

    @property
    def workers_cleaned(self) -> Optional[int]:
        return self._get('workers_cleaned', None, False)



@register
class EnqueueTaskResponse(Model):
    _fields = {'desired_workers': ('desired_workers', None, False), 'enqueued': ('enqueued', None, False), 'queue_id': ('queue_id', None, False), 'task': ('task', 'AsyncTask', False), 'task_id': ('task_id', None, False), 'task_ids': ('task_ids', None, False), 'tasks': ('tasks', 'AsyncTask', True)}

    @property
    def desired_workers(self) -> Optional[int]:
        return self._get('desired_workers', None, False)

    @property
    def enqueued(self) -> Optional[int]:
        return self._get('enqueued', None, False)

    @property
    def queue_id(self) -> Optional[str]:
        return self._get('queue_id', None, False)

    @property
    def task(self) -> Optional["AsyncTask"]:
        return self._get('task', "AsyncTask", False)

    @property
    def task_id(self) -> Optional[str]:
        return self._get('task_id', None, False)

    @property
    def task_ids(self) -> Optional[List[str]]:
        return self._get('task_ids', None, False)

    @property
    def tasks(self) -> Optional[List["AsyncTask"]]:
        return self._get('tasks', "AsyncTask", True)



@register
class ListQueueTasksResponse(Model):
    _fields = {'count': ('count', None, False), 'queue_id': ('queue_id', None, False), 'tasks': ('tasks', 'AsyncTask', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def queue_id(self) -> Optional[str]:
        return self._get('queue_id', None, False)

    @property
    def tasks(self) -> Optional[List["AsyncTask"]]:
        return self._get('tasks', "AsyncTask", True)



@register
class ListTemplatesResponse(Model):
    _fields = {'count': ('count', None, False), 'templates': ('templates', 'TemplateCatalogItem', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def templates(self) -> Optional[List["TemplateCatalogItem"]]:
        return self._get('templates', "TemplateCatalogItem", True)



@register
class ListVolumesResponse(Model):
    _fields = {'volumes': ('volumes', 'VolumeInfo', True)}

    @property
    def volumes(self) -> Optional[List["VolumeInfo"]]:
        return self._get('volumes', "VolumeInfo", True)



@register
class GetVolumeResponse(Model):
    _fields = {'files': ('files', 'VolumeFileEntry', True), 'volume': ('volume', 'VolumeInfo', False)}

    @property
    def files(self) -> Optional[List["VolumeFileEntry"]]:
        return self._get('files', "VolumeFileEntry", True)

    @property
    def volume(self) -> Optional["VolumeInfo"]:
        return self._get('volume', "VolumeInfo", False)



@register
class DeleteVolumeResponse(Model):
    _fields = {'deleted': ('deleted', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)



@register
class BackupVolumeResponse(Model):
    _fields = {'backend': ('backend', None, False), 'bytes': ('bytes', None, False), 'created_at': ('created_at', None, False), 'encrypted': ('encrypted', None, False), 'etag': ('etag', None, False), 'key': ('key', None, False), 'project_id': ('project_id', None, False), 'sha256': ('sha256', None, False), 'volume_id': ('volume_id', None, False)}

    @property
    def backend(self) -> Optional[str]:
        return self._get('backend', None, False)

    @property
    def bytes(self) -> Optional[int]:
        return self._get('bytes', None, False)

    @property
    def created_at(self) -> Optional[str]:
        return self._get('created_at', None, False)

    @property
    def encrypted(self) -> Optional[bool]:
        return self._get('encrypted', None, False)

    @property
    def etag(self) -> Optional[str]:
        return self._get('etag', None, False)

    @property
    def key(self) -> Optional[str]:
        return self._get('key', None, False)

    @property
    def project_id(self) -> Optional[str]:
        return self._get('project_id', None, False)

    @property
    def sha256(self) -> Optional[str]:
        return self._get('sha256', None, False)

    @property
    def volume_id(self) -> Optional[str]:
        return self._get('volume_id', None, False)



@register
class ListVolumeBackupsResponse(Model):
    _fields = {'backend': ('backend', None, False), 'backups': ('backups', 'ObjectInfo', True), 'volume_id': ('volume_id', None, False)}

    @property
    def backend(self) -> Optional[str]:
        return self._get('backend', None, False)

    @property
    def backups(self) -> Optional[List["ObjectInfo"]]:
        return self._get('backups', "ObjectInfo", True)

    @property
    def volume_id(self) -> Optional[str]:
        return self._get('volume_id', None, False)



@register
class UploadVolumeFileResponse(Model):
    _fields = {'bytes_written': ('bytes_written', None, False), 'path': ('path', None, False)}

    @property
    def bytes_written(self) -> Optional[int]:
        return self._get('bytes_written', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)



@register
class DeleteVolumeFileResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'path': ('path', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def path(self) -> Optional[str]:
        return self._get('path', None, False)



@register
class ImportVolumeResponse(Model):
    _fields = {'bytes': ('bytes', None, False), 'imported_files': ('imported_files', None, False), 'replace': ('replace', None, False)}

    @property
    def bytes(self) -> Optional[int]:
        return self._get('bytes', None, False)

    @property
    def imported_files(self) -> Optional[int]:
        return self._get('imported_files', None, False)

    @property
    def replace(self) -> Optional[bool]:
        return self._get('replace', None, False)



@register
class RestoreVolumeResponse(Model):
    _fields = {'backend': ('backend', None, False), 'bytes': ('bytes', None, False), 'imported_files': ('imported_files', None, False), 'replace': ('replace', None, False), 'restored_key': ('restored_key', None, False), 'volume_id': ('volume_id', None, False)}

    @property
    def backend(self) -> Optional[str]:
        return self._get('backend', None, False)

    @property
    def bytes(self) -> Optional[int]:
        return self._get('bytes', None, False)

    @property
    def imported_files(self) -> Optional[int]:
        return self._get('imported_files', None, False)

    @property
    def replace(self) -> Optional[bool]:
        return self._get('replace', None, False)

    @property
    def restored_key(self) -> Optional[str]:
        return self._get('restored_key', None, False)

    @property
    def volume_id(self) -> Optional[str]:
        return self._get('volume_id', None, False)



@register
class ListWebhooksResponse(Model):
    _fields = {'webhooks': ('webhooks', 'WebhookEndpointInfo', True)}

    @property
    def webhooks(self) -> Optional[List["WebhookEndpointInfo"]]:
        return self._get('webhooks', "WebhookEndpointInfo", True)



@register
class DeleteWebhookResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class ListWebhookDeliveriesResponse(Model):
    _fields = {'deliveries': ('deliveries', 'WebhookDelivery', True)}

    @property
    def deliveries(self) -> Optional[List["WebhookDelivery"]]:
        return self._get('deliveries', "WebhookDelivery", True)



@register
class SendWorkflowEventResponse(Model):
    _fields = {'delivered': ('delivered', None, False), 'event_name': ('event_name', None, False), 'run': ('run', 'WorkflowRun', False), 'woke_run': ('woke_run', None, False)}

    @property
    def delivered(self) -> Optional[bool]:
        return self._get('delivered', None, False)

    @property
    def event_name(self) -> Optional[str]:
        return self._get('event_name', None, False)

    @property
    def run(self) -> Optional["WorkflowRun"]:
        return self._get('run', "WorkflowRun", False)

    @property
    def woke_run(self) -> Optional[bool]:
        return self._get('woke_run', None, False)



@register
class ListWorkflowsResponse(Model):
    _fields = {'count': ('count', None, False), 'workflows': ('workflows', 'WorkflowInfo', True)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def workflows(self) -> Optional[List["WorkflowInfo"]]:
        return self._get('workflows', "WorkflowInfo", True)



@register
class DeleteWorkflowResponse(Model):
    _fields = {'deleted': ('deleted', None, False), 'id': ('id', None, False)}

    @property
    def deleted(self) -> Optional[bool]:
        return self._get('deleted', None, False)

    @property
    def id(self) -> Optional[str]:
        return self._get('id', None, False)



@register
class ListWorkflowRunsResponse(Model):
    _fields = {'count': ('count', None, False), 'runs': ('runs', 'WorkflowRun', True), 'workflow_id': ('workflow_id', None, False)}

    @property
    def count(self) -> Optional[int]:
        return self._get('count', None, False)

    @property
    def runs(self) -> Optional[List["WorkflowRun"]]:
        return self._get('runs', "WorkflowRun", True)

    @property
    def workflow_id(self) -> Optional[str]:
        return self._get('workflow_id', None, False)



# Friendlier names for the most used results.
SandboxDetails = GetSandboxDetailsResponse
PreviewToken = CreatePreviewTokenResponse
SandboxUsage = DeleteSandboxResponse


ROUTES = [
    ('GET', '/v1/account', 'GetAccountResponse', False),
    ('GET', '/v1/account/usage', 'GetAccountUsageResponse', False),
    ('GET', '/v1/approvals', 'ListApprovalsResponse', False),
    ('GET', '/v1/archives', 'ListArchivesResponse', False),
    ('DELETE', '/v1/archives/{id}', 'DeleteArchiveResponse', False),
    ('POST', '/v1/archives/{id}/restore', 'RestoreArchiveResponse', False),
    ('GET', '/v1/audit/export', 'AuditExportResponse', False),
    ('GET', '/v1/audit/query', 'AuditQueryResponse', False),
    ('GET', '/v1/audit/verify', 'BrokerAuditVerificationResult', False),
    ('POST', '/v1/batch', 'BatchJob', False),
    ('GET', '/v1/batch', 'ListBatchResponse', False),
    ('GET', '/v1/batch/{id}', 'BatchJob', False),
    ('POST', '/v1/batch/{id}/cancel', 'CancelBatchResponse', False),
    ('GET', '/v1/batch/{id}/results', 'GetBatchResultsResponse', False),
    ('GET', '/v1/billing/invoice', 'GetInvoiceResponse', False),
    ('GET', '/v1/billing/per-sandbox', 'GetPerSandboxBillingResponse', False),
    ('GET', '/v1/billing/spend', 'SpendSummary', False),
    ('GET', '/v1/certificates', 'ListCertificatesResponse', False),
    ('POST', '/v1/certificates', 'CreateCertificateResponse', False),
    ('DELETE', '/v1/certificates/{id}', 'DeleteCertificateResponse', False),
    ('GET', '/v1/checkpoints/{checkpoint_id}', 'CheckpointRecord', False),
    ('DELETE', '/v1/checkpoints/{checkpoint_id}', 'DeleteCheckpointResponse', False),
    ('GET', '/v1/compute-tiers', 'ListComputeTiersResponse', False),
    ('POST', '/v1/crons', 'CronJob', False),
    ('GET', '/v1/crons', 'ListCronsResponse', False),
    ('PUT', '/v1/crons/{id}', 'CronJob', False),
    ('DELETE', '/v1/crons/{id}', 'DeleteCronResponse', False),
    ('GET', '/v1/crons/{id}/runs', 'ListCronRunsResponse', False),
    ('POST', '/v1/crons/{id}/trigger', 'CronRun', False),
    ('POST', '/v1/dicts', 'CreateDictResponse', False),
    ('GET', '/v1/dicts', 'ListDictsResponse', False),
    ('DELETE', '/v1/dicts/{name}', 'DeleteDictResponse', False),
    ('GET', '/v1/dicts/{name}/items', 'DictListItemsResponse', False),
    ('PUT', '/v1/dicts/{name}/items/{key}', 'DictPutItemResponse', False),
    ('GET', '/v1/dicts/{name}/items/{key}', 'DictGetItemResponse', False),
    ('DELETE', '/v1/dicts/{name}/items/{key}', 'DictDeleteItemResponse', False),
    ('POST', '/v1/domains', 'CustomDomainRecord', False),
    ('GET', '/v1/domains', 'ListCustomDomainsResponse', False),
    ('GET', '/v1/domains/{id}', 'CustomDomainRecord', False),
    ('DELETE', '/v1/domains/{id}', 'DeleteCustomDomainResponse', False),
    ('POST', '/v1/domains/{id}/verify', 'CustomDomainRecord', False),
    ('GET', '/v1/exit-snapshots', 'ListExitSnapshotsResponse', False),
    ('DELETE', '/v1/exit-snapshots/{id}', 'DeleteExitSnapshotResponse', False),
    ('PUT', '/v1/files/signed', 'SignedFileTransferPutResponse', False),
    ('POST', '/v1/functions', 'ServerlessFunction', False),
    ('GET', '/v1/functions', 'ListFunctionsResponse', False),
    ('GET', '/v1/functions/{id}', 'ServerlessFunction', False),
    ('DELETE', '/v1/functions/{id}', 'DeleteFunctionResponse', False),
    ('POST', '/v1/functions/{id}/invoke', 'InvokeFunctionResponse', False),
    ('GET', '/v1/images', 'ListImagesResponse', False),
    ('POST', '/v1/images/build', 'BuildImageResponse', False),
    ('POST', '/v1/images/from-registry', 'FromRegistryImageResponse', False),
    ('GET', '/v1/images/{id}', 'BuiltImage', False),
    ('POST', '/v1/integrations/claude-managed-agents/worker-config', 'ClaudeManagedAgentsConfigResponse', False),
    ('POST', '/v1/mcp/composio', 'ComposioMCPResponse', False),
    ('POST', '/v1/mcp/tools', 'ManagedToolsMCPResponse', False),
    ('GET', '/v1/mesh', 'ListMeshPeersResponse', False),
    ('POST', '/v1/mesh/connect/{peer}/{port}', 'MeshTCPConnectResponse', False),
    ('GET', '/v1/mesh/dns', 'ResolveMeshDNSResponse', False),
    ('GET', '/v1/mesh/peers', 'ListMeshPeersPeersResponse', False),
    ('POST', '/v1/proxies', 'WorkspaceProxy', False),
    ('GET', '/v1/proxies', 'ListProxiesResponse', False),
    ('GET', '/v1/proxies/{id}', 'WorkspaceProxy', False),
    ('DELETE', '/v1/proxies/{id}', 'DeleteProxyResponse', False),
    ('POST', '/v1/queues', 'CreateQueueResponse', False),
    ('GET', '/v1/queues', 'ListQueuesResponse', False),
    ('DELETE', '/v1/queues/{name}', 'DeleteQueueResponse', False),
    ('POST', '/v1/queues/{name}/get', 'QueueGetResponse', False),
    ('GET', '/v1/queues/{name}/len', 'QueueLenResponse', False),
    ('POST', '/v1/queues/{name}/put', 'QueuePutResponse', False),
    ('GET', '/v1/regions', 'ListRegionsResponse', False),
    ('GET', '/v1/registries', 'ListRegistriesResponse', False),
    ('POST', '/v1/registries', 'CreateRegistryResponse', False),
    ('DELETE', '/v1/registries/{id}', 'DeleteRegistryResponse', False),
    ('POST', '/v1/sandboxes', 'SandboxSummary', False),
    ('DELETE', '/v1/sandboxes/{id}', 'DeleteSandboxResponse', False),
    ('GET', '/v1/sandboxes/{id}', 'GetSandboxDetailsResponse', False),
    ('PATCH', '/v1/sandboxes/{id}', 'PatchSandboxResponse', False),
    ('GET', '/v1/sandboxes/{id}/agent/health', 'AgentHealthResponse', False),
    ('GET', '/v1/sandboxes/{id}/agent/models', 'AgentModelsResponse', False),
    ('POST', '/v1/sandboxes/{id}/agent/responses', 'AgentResponse', False),
    ('GET', '/v1/sandboxes/{id}/agent/sessions', 'ListAgentSessionsResponse', False),
    ('POST', '/v1/sandboxes/{id}/agent/sessions', 'AgentSession', False),
    ('GET', '/v1/sandboxes/{id}/agent/sessions/{sess_id}', 'AgentSession', False),
    ('PATCH', '/v1/sandboxes/{id}/agent/sessions/{sess_id}', 'AgentSession', False),
    ('DELETE', '/v1/sandboxes/{id}/agent/sessions/{sess_id}', 'DeleteAgentSessionResponse', False),
    ('GET', '/v1/sandboxes/{id}/agent/sessions/{sess_id}/participants', 'AgentSessionParticipantsResponse', False),
    ('POST', '/v1/sandboxes/{id}/agent/sessions/{sess_id}/steer', 'SteerAgentSessionResponse', False),
    ('GET', '/v1/sandboxes/{id}/agent/sessions/{sess_id}/steer', 'ListAgentSteeringResponse', False),
    ('POST', '/v1/sandboxes/{id}/android/adb', 'AndroidADBResponse', False),
    ('POST', '/v1/sandboxes/{id}/android/key', 'AndroidKeyResponse', False),
    ('GET', '/v1/sandboxes/{id}/android/screenshot', 'AndroidScreenshotResponse', False),
    ('GET', '/v1/sandboxes/{id}/android/status', 'AndroidStatusResponse', False),
    ('POST', '/v1/sandboxes/{id}/android/swipe', 'AndroidSwipeResponse', False),
    ('POST', '/v1/sandboxes/{id}/android/tap', 'AndroidTapResponse', False),
    ('POST', '/v1/sandboxes/{id}/android/type', 'AndroidTypeResponse', False),
    ('POST', '/v1/sandboxes/{id}/android/wait', 'AndroidWaitResponse', False),
    ('POST', '/v1/sandboxes/{id}/archive', 'SandboxArchive', False),
    ('GET', '/v1/sandboxes/{id}/audit', 'GetSandboxAuditResponse', False),
    ('GET', '/v1/sandboxes/{id}/awake', 'WhyAwakeResponse', False),
    ('POST', '/v1/sandboxes/{id}/backups', 'SandboxBackupRecord', False),
    ('GET', '/v1/sandboxes/{id}/backups', 'ListSandboxBackupsResponse', False),
    ('DELETE', '/v1/sandboxes/{id}/backups/{backup_id}', 'DeleteSandboxBackupResponse', False),
    ('POST', '/v1/sandboxes/{id}/branch', 'BranchSandboxResponse', False),
    ('GET', '/v1/sandboxes/{id}/buckets', 'ListBucketsResponse', False),
    ('POST', '/v1/sandboxes/{id}/buckets/mount', 'BucketMount', False),
    ('POST', '/v1/sandboxes/{id}/buckets/sync', 'SyncBucketsResponse', False),
    ('GET', '/v1/sandboxes/{id}/budget', 'GetSandboxBudgetResponse', False),
    ('PATCH', '/v1/sandboxes/{id}/budget', 'PatchSandboxBudgetResponse', False),
    ('POST', '/v1/sandboxes/{id}/budget/top-up', 'TopUpSandboxBudgetResponse', False),
    ('POST', '/v1/sandboxes/{id}/channels/{channel}/webhook', 'ChannelWebhookResponse', False),
    ('POST', '/v1/sandboxes/{id}/checkpoints', 'CheckpointRecord', False),
    ('GET', '/v1/sandboxes/{id}/checkpoints', 'ListCheckpointsResponse', False),
    ('POST', '/v1/sandboxes/{id}/checkpoints/{checkpoint_id}/rollback', 'RollbackCheckpointResponse', False),
    ('POST', '/v1/sandboxes/{id}/code/run', 'CodeRunResponse', False),
    ('POST', '/v1/sandboxes/{id}/connect', 'ConnectSandboxResponse', False),
    ('GET', '/v1/sandboxes/{id}/desktop/cdp', 'DesktopCDPResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/click', 'DesktopClickResponse', False),
    ('GET', '/v1/sandboxes/{id}/desktop/cursor', 'DesktopCursorResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/drag', 'DesktopDragResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/key', 'DesktopKeyResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/launch', 'DesktopLaunchResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/mouse', 'DesktopMouseResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/move', 'DesktopMoveResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/open', 'DesktopOpenResponse', False),
    ('GET', '/v1/sandboxes/{id}/desktop/screen', 'DesktopScreenResponse', False),
    ('PUT', '/v1/sandboxes/{id}/desktop/screen', 'DesktopResizeResponse', False),
    ('GET', '/v1/sandboxes/{id}/desktop/screenshot', 'DesktopScreenshotResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/scroll', 'DesktopScrollResponse', False),
    ('GET', '/v1/sandboxes/{id}/desktop/stream', 'DesktopStreamResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/type', 'DesktopTypeResponse', False),
    ('GET', '/v1/sandboxes/{id}/desktop/windows', 'DesktopWindowsResponse', False),
    ('POST', '/v1/sandboxes/{id}/desktop/windows/{window_id}/focus', 'DesktopWindowFocusResponse', False),
    ('GET', '/v1/sandboxes/{id}/events', 'GetSandboxEventsResponse', False),
    ('PUT', '/v1/sandboxes/{id}/files', 'FileWriteResult', False),
    ('POST', '/v1/sandboxes/{id}/files/archive', 'FilesArchivePostResponse', False),
    ('POST', '/v1/sandboxes/{id}/fork', 'ForkSandboxResponse', False),
    ('POST', '/v1/sandboxes/{id}/fs/chmod', 'FsChmodResponse', False),
    ('DELETE', '/v1/sandboxes/{id}/fs/delete', 'FsDeleteResponse', False),
    ('POST', '/v1/sandboxes/{id}/fs/find', 'FsFindResponse', False),
    ('GET', '/v1/sandboxes/{id}/fs/list', 'FsListResponse', False),
    ('POST', '/v1/sandboxes/{id}/fs/mkdir', 'FsMkdirResponse', False),
    ('POST', '/v1/sandboxes/{id}/fs/move', 'FsMoveResponse', False),
    ('POST', '/v1/sandboxes/{id}/fs/presign', 'PresignFileResponse', False),
    ('POST', '/v1/sandboxes/{id}/fs/replace', 'FsReplaceResponse', False),
    ('POST', '/v1/sandboxes/{id}/fs/search', 'FsSearchResponse', False),
    ('GET', '/v1/sandboxes/{id}/fs/stat', 'FsStatResponse', False),
    ('PUT', '/v1/sandboxes/{id}/fs/write', 'FsWriteResponse', False),
    ('POST', '/v1/sandboxes/{id}/git/add', 'GitAddResponse', False),
    ('GET', '/v1/sandboxes/{id}/git/branches', 'GitBranchesResponse', False),
    ('POST', '/v1/sandboxes/{id}/git/checkout', 'GitCheckoutResponse', False),
    ('POST', '/v1/sandboxes/{id}/git/clone', 'GitCloneResponse', False),
    ('POST', '/v1/sandboxes/{id}/git/commit', 'GitCommitResponse', False),
    ('POST', '/v1/sandboxes/{id}/git/pull', 'GitPullResponse', False),
    ('POST', '/v1/sandboxes/{id}/git/push', 'GitPushResponse', False),
    ('GET', '/v1/sandboxes/{id}/git/status', 'GitStatusResponse', False),
    ('GET', '/v1/sandboxes/{id}/integrations', 'ListSandboxIntegrationsResponse', False),
    ('GET', '/v1/sandboxes/{id}/integrations/catalog', 'ListIntegrationsCatalogResponse', False),
    ('POST', '/v1/sandboxes/{id}/integrations/connect', 'SandboxIntegrationConnection', False),
    ('DELETE', '/v1/sandboxes/{id}/integrations/{conn_id}', 'DeleteSandboxIntegrationResponse', False),
    ('POST', '/v1/sandboxes/{id}/interpreter/contexts', 'CreateCodeContextResponse', False),
    ('GET', '/v1/sandboxes/{id}/interpreter/contexts', 'ListCodeContextsResponse', False),
    ('DELETE', '/v1/sandboxes/{id}/interpreter/contexts/{ctx_id}', 'DeleteCodeContextResponse', False),
    ('POST', '/v1/sandboxes/{id}/interpreter/contexts/{ctx_id}/run', 'CodeRunResponse', False),
    ('PUT', '/v1/sandboxes/{id}/lifecycle', 'LifecyclePolicy', False),
    ('POST', '/v1/sandboxes/{id}/mcp', 'SandboxMCPResponse', False),
    ('POST', '/v1/sandboxes/{id}/mcp/servers', 'ConfigureSandboxMCPResponse', False),
    ('GET', '/v1/sandboxes/{id}/mcp/servers', 'GetSandboxMCPResponse', False),
    ('GET', '/v1/sandboxes/{id}/mesh', 'GetSandboxMeshResponse', False),
    ('PATCH', '/v1/sandboxes/{id}/mesh', 'MeshPeer', False),
    ('POST', '/v1/sandboxes/{id}/mesh/sync-hosts', 'SyncMeshHostsResponse', False),
    ('GET', '/v1/sandboxes/{id}/metrics', 'GetSandboxMetricsResponse', False),
    ('GET', '/v1/sandboxes/{id}/policy', 'BrokerPolicyPublicView', False),
    ('PUT', '/v1/sandboxes/{id}/preview-policy', 'SetPreviewPolicyResponse', False),
    ('POST', '/v1/sandboxes/{id}/preview-token', 'CreatePreviewTokenResponse', False),
    ('POST', '/v1/sandboxes/{id}/processes', 'ProcessStarted', False),
    ('GET', '/v1/sandboxes/{id}/processes', 'ListProcessesResponse', False),
    ('GET', '/v1/sandboxes/{id}/processes/{pid}', 'ProcessInfo', False),
    ('GET', '/v1/sandboxes/{id}/processes/{pid}/output', 'ProcessOutput', False),
    ('POST', '/v1/sandboxes/{id}/processes/{pid}/signal', 'ProcessSignalResponse', False),
    ('POST', '/v1/sandboxes/{id}/processes/{pid}/stdin', 'ProcessStdinResponse', False),
    ('POST', '/v1/sandboxes/{id}/processes/{pid}/stdin/close', 'ProcessStdinCloseResponse', False),
    ('POST', '/v1/sandboxes/{id}/public-ports', 'PublicPort', False),
    ('GET', '/v1/sandboxes/{id}/public-ports', 'ListPublicPortsResponse', False),
    ('DELETE', '/v1/sandboxes/{id}/public-ports/{port_id}', 'DeletePublicPortResponse', False),
    ('POST', '/v1/sandboxes/{id}/resize', 'ResizeSandboxResponse', False),
    ('POST', '/v1/sandboxes/{id}/restore', 'RestoreSandboxBackupResponse', False),
    ('POST', '/v1/sandboxes/{id}/resume', 'ResumeSandboxResponse', False),
    ('POST', '/v1/sandboxes/{id}/revoke', 'RevokeSandboxResponse', False),
    ('GET', '/v1/sandboxes/{id}/scale-to-zero', 'GetScaleToZeroResponse', False),
    ('PUT', '/v1/sandboxes/{id}/scale-to-zero', 'ScaleToZeroPolicy', False),
    ('PATCH', '/v1/sandboxes/{id}/scale-to-zero', 'ScaleToZeroPolicy', False),
    ('POST', '/v1/sandboxes/{id}/sessions', 'CreateSessionResponse', False),
    ('GET', '/v1/sandboxes/{id}/sessions', 'ListSessionsResponse', False),
    ('DELETE', '/v1/sandboxes/{id}/sessions/{sess_id}', 'DeleteSessionResponse', False),
    ('GET', '/v1/sandboxes/{id}/sessions/{sess_id}/commands/{cmd_id}/logs', 'SessionLogsResponse', False),
    ('POST', '/v1/sandboxes/{id}/sessions/{sess_id}/exec', 'SessionExecResponse', False),
    ('POST', '/v1/sandboxes/{id}/snapshots', 'CreateSnapshotResponse', False),
    ('GET', '/v1/sandboxes/{id}/spending', 'GetSandboxSpendingResponse', False),
    ('POST', '/v1/sandboxes/{id}/ssh', 'CreateSSHTokenResponse', False),
    ('GET', '/v1/sandboxes/{id}/ssh', 'ListSSHTokensResponse', False),
    ('DELETE', '/v1/sandboxes/{id}/ssh/{token_id}', 'RevokeSSHTokenResponse', False),
    ('POST', '/v1/sandboxes/{id}/standby', 'StandbySandboxResponse', False),
    ('GET', '/v1/sandboxes/{id}/timeline', 'GetSandboxTimelineResponse', False),
    ('GET', '/v1/sandboxes/{id}/traces', 'GetSandboxTracesResponse', False),
    ('POST', '/v1/sandboxes/{id}/tunnels', 'CreateTunnelResponse', False),
    ('GET', '/v1/sandboxes/{id}/tunnels', 'ListActiveTunnelsResponse', False),
    ('DELETE', '/v1/sandboxes/{id}/tunnels/{tunnel_id}', 'CloseActiveTunnelResponse', False),
    ('POST', '/v1/sandboxes/{id}/update', 'UpdateSandboxResponse', False),
    ('GET', '/v1/search/brave', 'BraveSearchResponse', False),
    ('POST', '/v1/search/brave', 'BraveSearchPostResponse', False),
    ('GET', '/v1/search/exa', 'ExaSearchResponse', False),
    ('POST', '/v1/search/exa', 'ExaSearchResponse', False),
    ('GET', '/v1/secrets', 'ListOrgSecretsResponse', False),
    ('POST', '/v1/secrets', 'CreateOrgSecretResponse', False),
    ('PUT', '/v1/secrets/{name}', 'UpdateOrgSecretResponse', False),
    ('DELETE', '/v1/secrets/{name}', 'DeleteOrgSecretResponse', False),
    ('GET', '/v1/services', 'ListServicesResponse', False),
    ('GET', '/v1/settings/otel', 'GetOTelSettingsResponse', False),
    ('PUT', '/v1/settings/otel', 'PutOTelSettingsResponse', False),
    ('POST', '/v1/settings/otel/test', 'TestOTelSettingsResponse', False),
    ('GET', '/v1/snapshots', 'ListSnapshotsResponse', False),
    ('POST', '/v1/snapshots/spawn', 'SpawnFromSnapshotResponse', False),
    ('DELETE', '/v1/snapshots/{id}', 'DeleteSnapshotResponse', False),
    ('POST', '/v1/snapshots/{id}/spawn', 'SpawnSnapshotResponse', False),
    ('POST', '/v1/task-queues', 'TaskQueueInfo', False),
    ('GET', '/v1/task-queues', 'ListTaskQueuesResponse', False),
    ('GET', '/v1/task-queues/{id}', 'TaskQueueInfo', False),
    ('PATCH', '/v1/task-queues/{id}', 'TaskQueueInfo', False),
    ('DELETE', '/v1/task-queues/{id}', 'DeleteTaskQueueResponse', False),
    ('POST', '/v1/task-queues/{id}/tasks', 'EnqueueTaskResponse', False),
    ('GET', '/v1/task-queues/{id}/tasks', 'ListQueueTasksResponse', False),
    ('GET', '/v1/tasks/{task_id}', 'AsyncTask', False),
    ('POST', '/v1/tasks/{task_id}/cancel', 'AsyncTask', False),
    ('POST', '/v1/tasks/{task_id}/retry', 'AsyncTask', False),
    ('GET', '/v1/templates', 'ListTemplatesResponse', False),
    ('POST', '/v1/volumes', 'VolumeRecord', False),
    ('GET', '/v1/volumes', 'ListVolumesResponse', False),
    ('GET', '/v1/volumes/{id}', 'GetVolumeResponse', False),
    ('DELETE', '/v1/volumes/{id}', 'DeleteVolumeResponse', False),
    ('POST', '/v1/volumes/{id}/backup', 'BackupVolumeResponse', False),
    ('GET', '/v1/volumes/{id}/backups', 'ListVolumeBackupsResponse', False),
    ('PUT', '/v1/volumes/{id}/files', 'UploadVolumeFileResponse', False),
    ('DELETE', '/v1/volumes/{id}/files', 'DeleteVolumeFileResponse', False),
    ('POST', '/v1/volumes/{id}/import', 'ImportVolumeResponse', False),
    ('POST', '/v1/volumes/{id}/restore', 'RestoreVolumeResponse', False),
    ('POST', '/v1/webhooks', 'WebhookEndpoint', False),
    ('GET', '/v1/webhooks', 'ListWebhooksResponse', False),
    ('DELETE', '/v1/webhooks/{id}', 'DeleteWebhookResponse', False),
    ('GET', '/v1/webhooks/{id}/deliveries', 'ListWebhookDeliveriesResponse', False),
    ('POST', '/v1/webhooks/{id}/test', 'WebhookDelivery', False),
    ('GET', '/v1/whoami', 'AuthPrincipal', False),
    ('GET', '/v1/workflow-runs/{run_id}', 'WorkflowRun', False),
    ('POST', '/v1/workflow-runs/{run_id}/cancel', 'WorkflowRun', False),
    ('POST', '/v1/workflow-runs/{run_id}/events/{event_name}', 'SendWorkflowEventResponse', False),
    ('POST', '/v1/workflow-runs/{run_id}/resume', 'WorkflowRun', False),
    ('POST', '/v1/workflows', 'WorkflowInfo', False),
    ('GET', '/v1/workflows', 'ListWorkflowsResponse', False),
    ('GET', '/v1/workflows/{id}', 'WorkflowInfo', False),
    ('DELETE', '/v1/workflows/{id}', 'DeleteWorkflowResponse', False),
    ('POST', '/v1/workflows/{id}/runs', 'WorkflowRun', False),
    ('GET', '/v1/workflows/{id}/runs', 'ListWorkflowRunsResponse', False),
]
add_routes(ROUTES)

__all__ = [
    'ActiveTunnelView',
    'AgentHealthResponse',
    'AgentMessage',
    'AgentModelsResponse',
    'AgentResponse',
    'AgentSession',
    'AgentSessionEvent',
    'AgentSessionParticipantsResponse',
    'AgentStreamEvent',
    'AndroidADBResponse',
    'AndroidKeyResponse',
    'AndroidScreenshotResponse',
    'AndroidStatusResponse',
    'AndroidSwipeResponse',
    'AndroidTapResponse',
    'AndroidTypeResponse',
    'AndroidWaitResponse',
    'AsyncTask',
    'AuditExportResponse',
    'AuditQueryResponse',
    'AuthPrincipal',
    'AutoscalerInfo',
    'BackupVolumeResponse',
    'BatchItem',
    'BatchJob',
    'BillingBilledEvent',
    'BillingSandboxMeter',
    'BranchSandboxResponse',
    'BranchSandboxResponseBranches',
    'BraveSearchPostResponse',
    'BraveSearchPostResponseDiscussions',
    'BraveSearchPostResponseDiscussionsResults',
    'BraveSearchPostResponseDiscussionsResultsData',
    'BraveSearchPostResponseDiscussionsResultsMetaUrl',
    'BraveSearchPostResponseFaq',
    'BraveSearchPostResponseFaqResults',
    'BraveSearchPostResponseFaqResultsMetaUrl',
    'BraveSearchPostResponseInfobox',
    'BraveSearchPostResponseInfoboxResults',
    'BraveSearchPostResponseInfoboxResultsImages',
    'BraveSearchPostResponseInfoboxResultsProfiles',
    'BraveSearchPostResponseInfoboxResultsProviders',
    'BraveSearchPostResponseMixed',
    'BraveSearchPostResponseMixedMain',
    'BraveSearchPostResponseQuery',
    'BraveSearchPostResponseVideos',
    'BraveSearchPostResponseVideosResults',
    'BraveSearchPostResponseVideosResultsMetaUrl',
    'BraveSearchPostResponseVideosResultsThumbnail',
    'BraveSearchPostResponseVideosResultsVideo',
    'BraveSearchPostResponseWeb',
    'BraveSearchPostResponseWebResults',
    'BraveSearchPostResponseWebResultsMetaUrl',
    'BraveSearchPostResponseWebResultsProfile',
    'BraveSearchPostResponseWebResultsThumbnail',
    'BraveSearchResponse',
    'BraveSearchResponseDiscussions',
    'BraveSearchResponseDiscussionsResults',
    'BraveSearchResponseDiscussionsResultsData',
    'BraveSearchResponseDiscussionsResultsMetaUrl',
    'BraveSearchResponseFaq',
    'BraveSearchResponseFaqResults',
    'BraveSearchResponseFaqResultsMetaUrl',
    'BraveSearchResponseInfobox',
    'BraveSearchResponseInfoboxResults',
    'BraveSearchResponseInfoboxResultsImages',
    'BraveSearchResponseInfoboxResultsProfiles',
    'BraveSearchResponseInfoboxResultsProviders',
    'BraveSearchResponseMixed',
    'BraveSearchResponseMixedMain',
    'BraveSearchResponseQuery',
    'BraveSearchResponseVideos',
    'BraveSearchResponseVideosResults',
    'BraveSearchResponseVideosResultsMetaUrl',
    'BraveSearchResponseVideosResultsThumbnail',
    'BraveSearchResponseVideosResultsVideo',
    'BraveSearchResponseWeb',
    'BraveSearchResponseWebResults',
    'BraveSearchResponseWebResultsArticle',
    'BraveSearchResponseWebResultsArticleAuthor',
    'BraveSearchResponseWebResultsArticlePublisher',
    'BraveSearchResponseWebResultsArticlePublisherThumbnail',
    'BraveSearchResponseWebResultsFaq',
    'BraveSearchResponseWebResultsFaqItems',
    'BraveSearchResponseWebResultsFaqItemsMetaUrl',
    'BraveSearchResponseWebResultsMetaUrl',
    'BraveSearchResponseWebResultsOrganization',
    'BraveSearchResponseWebResultsProfile',
    'BraveSearchResponseWebResultsThumbnail',
    'BrokerAuditChRow',
    'BrokerAuditCheckpoint',
    'BrokerAuditEvent',
    'BrokerAuditVerificationResult',
    'BrokerHTTPRule',
    'BrokerPolicy',
    'BrokerPolicyHTTPRule',
    'BrokerPolicyPublicView',
    'BucketMount',
    'BucketMountInfo',
    'BuildImageResponse',
    'BuildLogEvent',
    'BuiltImage',
    'CancelBatchResponse',
    'ChannelWebhookResponse',
    'Chart',
    'CheckpointRecord',
    'ClaudeManagedAgentsConfigResponse',
    'CloseActiveTunnelResponse',
    'CodeRunResponse',
    'ComposioMCPResponse',
    'ComposioMCPResponseError',
    'ComposioMCPResponseResult',
    'ComposioMCPResponseResultCapabilities',
    'ComposioMCPResponseResultContent',
    'ComposioMCPResponseResultServerInfo',
    'ComputeTierSpec',
    'ConfigureSandboxMCPResponse',
    'ConnectSandboxResponse',
    'ContainerRegistry',
    'CreateCertificateResponse',
    'CreateCodeContextResponse',
    'CreateDictResponse',
    'CreateOrgSecretResponse',
    'CreatePreviewTokenResponse',
    'CreateQueueResponse',
    'CreateRegistryResponse',
    'CreateSSHTokenResponse',
    'CreateSessionResponse',
    'CreateSnapshotResponse',
    'CreateTunnelResponse',
    'CronJob',
    'CronRun',
    'CustomDomainRecord',
    'DeclarativeImageSpec',
    'DeleteAgentSessionResponse',
    'DeleteArchiveResponse',
    'DeleteCertificateResponse',
    'DeleteCheckpointResponse',
    'DeleteCodeContextResponse',
    'DeleteCronResponse',
    'DeleteCustomDomainResponse',
    'DeleteDictResponse',
    'DeleteExitSnapshotResponse',
    'DeleteFunctionResponse',
    'DeleteOrgSecretResponse',
    'DeleteProxyResponse',
    'DeletePublicPortResponse',
    'DeleteQueueResponse',
    'DeleteRegistryResponse',
    'DeleteSandboxBackupResponse',
    'DeleteSandboxIntegrationResponse',
    'DeleteSandboxResponse',
    'DeleteSandboxResponseUsage',
    'DeleteSessionResponse',
    'DeleteSnapshotResponse',
    'DeleteTaskQueueResponse',
    'DeleteVolumeFileResponse',
    'DeleteVolumeResponse',
    'DeleteWebhookResponse',
    'DeleteWorkflowResponse',
    'DesktopCDPResponse',
    'DesktopClickResponse',
    'DesktopCursorResponse',
    'DesktopDragResponse',
    'DesktopKeyResponse',
    'DesktopLaunchResponse',
    'DesktopMouseResponse',
    'DesktopMoveResponse',
    'DesktopOpenResponse',
    'DesktopResizeResponse',
    'DesktopScreenResponse',
    'DesktopScreenshotResponse',
    'DesktopScrollResponse',
    'DesktopSize',
    'DesktopStreamResponse',
    'DesktopTypeResponse',
    'DesktopWindow',
    'DesktopWindowFocusResponse',
    'DesktopWindowsResponse',
    'DictDeleteItemResponse',
    'DictGetItemResponse',
    'DictListItemsResponse',
    'DictPutItemResponse',
    'EnqueueTaskResponse',
    'ExaSearchResponse',
    'ExaSearchResponseResults',
    'ExitSnapshotRecord',
    'FileWriteResult',
    'FilesArchivePostResponse',
    'ForkSandboxResponse',
    'FromRegistryImageResponse',
    'FsChmodResponse',
    'FsDeleteResponse',
    'FsFindResponse',
    'FsListResponse',
    'FsListResponseEntries',
    'FsMkdirResponse',
    'FsMoveResponse',
    'FsReplaceResponse',
    'FsSearchResponse',
    'FsSearchResponseMatches',
    'FsStatResponse',
    'FsWriteResponse',
    'GetAccountResponse',
    'GetAccountResponseLimits',
    'GetAccountResponsePricing',
    'GetAccountResponseRunning',
    'GetAccountResponseSpend',
    'GetAccountUsageResponse',
    'GetAccountUsageResponseCompute',
    'GetBatchResultsResponse',
    'GetInvoiceResponse',
    'GetInvoiceResponseLineItems',
    'GetOTelSettingsResponse',
    'GetPerSandboxBillingResponse',
    'GetSandboxAuditResponse',
    'GetSandboxBudgetResponse',
    'GetSandboxDetailsResponse',
    'GetSandboxDetailsResponseResources',
    'GetSandboxEventsResponse',
    'GetSandboxMCPResponse',
    'GetSandboxMeshResponse',
    'GetSandboxMetricsResponse',
    'GetSandboxMetricsResponseLimits',
    'GetSandboxMetricsResponseSeries',
    'GetSandboxSpendingResponse',
    'GetSandboxTimelineResponse',
    'GetSandboxTracesResponse',
    'GetScaleToZeroResponse',
    'GetVolumeResponse',
    'GitAddResponse',
    'GitBranchesResponse',
    'GitCheckoutResponse',
    'GitCloneResponse',
    'GitCommitResponse',
    'GitPullResponse',
    'GitPushResponse',
    'GitStatusResponse',
    'ImageSpec',
    'ImageSpecRegistryAuth',
    'ImportVolumeResponse',
    'IntegrationCatalogEntry',
    'InvokeFunctionResponse',
    'LifecyclePolicy',
    'ListActiveTunnelsResponse',
    'ListAgentSessionsResponse',
    'ListAgentSteeringResponse',
    'ListApprovalsResponse',
    'ListArchivesResponse',
    'ListBatchResponse',
    'ListBucketsResponse',
    'ListCertificatesResponse',
    'ListCheckpointsResponse',
    'ListCodeContextsResponse',
    'ListCodeContextsResponseContexts',
    'ListComputeTiersResponse',
    'ListComputeTiersResponseLimits',
    'ListComputeTiersResponsePricing',
    'ListCronRunsResponse',
    'ListCronsResponse',
    'ListCustomDomainsResponse',
    'ListDictsResponse',
    'ListExitSnapshotsResponse',
    'ListFunctionsResponse',
    'ListImagesResponse',
    'ListIntegrationsCatalogResponse',
    'ListMeshPeersPeersResponse',
    'ListMeshPeersResponse',
    'ListOrgSecretsResponse',
    'ListProcessesResponse',
    'ListProxiesResponse',
    'ListPublicPortsResponse',
    'ListQueueTasksResponse',
    'ListQueuesResponse',
    'ListRegionsResponse',
    'ListRegistriesResponse',
    'ListSSHTokensResponse',
    'ListSandboxBackupsResponse',
    'ListSandboxIntegrationsResponse',
    'ListServicesResponse',
    'ListSessionsResponse',
    'ListSessionsResponseSessions',
    'ListSessionsResponseSessionsCommands',
    'ListSnapshotsResponse',
    'ListTaskQueuesResponse',
    'ListTemplatesResponse',
    'ListVolumeBackupsResponse',
    'ListVolumesResponse',
    'ListWebhookDeliveriesResponse',
    'ListWebhooksResponse',
    'ListWorkflowRunsResponse',
    'ListWorkflowsResponse',
    'MCPServerInfo',
    'MCPServerSpec',
    'ManagedToolsMCPResponse',
    'ManagedToolsMCPResponseError',
    'ManagedToolsMCPResponseResult',
    'ManagedToolsMCPResponseResultCapabilities',
    'ManagedToolsMCPResponseResultContent',
    'ManagedToolsMCPResponseResultServerInfo',
    'MeshPeer',
    'MeshTCPConnectResponse',
    'OTelSettings',
    'ObjectInfo',
    'OrgSecret',
    'PatchSandboxBudgetResponse',
    'PatchSandboxResponse',
    'PresignFileResponse',
    'PreviewToken',
    'ProcessEvent',
    'ProcessInfo',
    'ProcessOutput',
    'ProcessSignalResponse',
    'ProcessStarted',
    'ProcessStdinCloseResponse',
    'ProcessStdinResponse',
    'PublicPort',
    'PutOTelSettingsResponse',
    'QueueGetResponse',
    'QueueLenResponse',
    'QueuePutResponse',
    'RegionStatus',
    'RegistryAuth',
    'ResizeSandboxResponse',
    'ResizeSandboxResponseResources',
    'ResolveMeshDNSResponse',
    'RestoreArchiveResponse',
    'RestoreSandboxBackupResponse',
    'RestoreVolumeResponse',
    'ResumeSandboxResponse',
    'RevokeSSHTokenResponse',
    'RevokeSandboxResponse',
    'RichResult',
    'RollbackCheckpointResponse',
    'SSHToken',
    'SandboxArchive',
    'SandboxAuditEntry',
    'SandboxBackupRecord',
    'SandboxDetails',
    'SandboxIntegrationConnection',
    'SandboxMCPResponse',
    'SandboxMCPResponseError',
    'SandboxNetworkRule',
    'SandboxSpendingRow',
    'SandboxSummary',
    'SandboxTraceRow',
    'SandboxUsage',
    'ScaleToZeroConfig',
    'ScaleToZeroPolicy',
    'SendWorkflowEventResponse',
    'ServerlessFunction',
    'ServiceSummary',
    'SessionExecResponse',
    'SessionLogsResponse',
    'SessionParticipant',
    'SetPreviewPolicyResponse',
    'SignedFileTransferPutResponse',
    'SnapshotRecord',
    'SpawnFromSnapshotResponse',
    'SpawnSnapshotResponse',
    'SpendSummary',
    'StandbySandboxResponse',
    'SteerAgentSessionResponse',
    'SteeringMessage',
    'SyncBucketsResponse',
    'SyncMeshHostsResponse',
    'TLSCertificate',
    'TaskQueueInfo',
    'TemplateCatalogItem',
    'TestOTelSettingsResponse',
    'TopUpSandboxBudgetResponse',
    'UpdateOrgSecretResponse',
    'UpdateSandboxResponse',
    'UploadVolumeFileResponse',
    'VolumeFileEntry',
    'VolumeInfo',
    'VolumeRecord',
    'WatchEvent',
    'WebhookDelivery',
    'WebhookEndpoint',
    'WebhookEndpointInfo',
    'WhyAwakeResponse',
    'WireGuardConfig',
    'WorkflowInfo',
    'WorkflowRun',
    'WorkflowStepCheckpoint',
    'WorkspaceProxy',
]
