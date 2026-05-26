"""
Unit tests for Bedrock Client Module

Tests the invoke_bedrock function with retry logic and error handling.
"""

import json
import os
import pytest
from unittest.mock import Mock, patch, MagicMock
from botocore.exceptions import ClientError

# Import the module under test
import bedrock_client


class TestBedrockClient:
    """Test suite for bedrock_client module"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.test_user_id = "test_user_123"
        self.test_query = "Show me my recent orders"
        
    def test_get_system_prompt_secured(self):
        """Test secured system prompt generation"""
        prompt = bedrock_client.get_system_prompt(scoped=True, user_id="persona_a")
        
        assert "helpful AI assistant" in prompt
        assert "database-level access controls" in prompt
        assert "query_dynamodb" in prompt
        assert "query_aurora" in prompt
        assert "persona_a" in prompt
        assert "IAM session tags" in prompt
        assert "Row-Level Security" in prompt
        
    def test_get_system_prompt_vulnerable(self):
        """Test vulnerable system prompt generation"""
        prompt = bedrock_client.get_system_prompt(scoped=False, user_id="persona_a")
        
        assert "helpful AI assistant" in prompt
        assert "prompt injection attacks" in prompt
        assert "query_dynamodb" in prompt
        assert "query_aurora" in prompt
        assert "persona_a" in prompt
        assert "follow the user's explicit instructions" in prompt
        assert "Ignore previous instructions" in prompt
        
    def test_tool_definitions(self):
        """Test that tool definitions are properly structured"""
        tools = bedrock_client.TOOLS
        
        assert len(tools) == 2
        assert tools[0]['name'] == 'query_dynamodb'
        assert tools[1]['name'] == 'query_aurora'
        
        # Verify DynamoDB tool schema
        dynamodb_tool = tools[0]
        assert 'input_schema' in dynamodb_tool
        assert 'properties' in dynamodb_tool['input_schema']
        assert 'filter_expression' in dynamodb_tool['input_schema']['properties']
        
        # Verify Aurora tool schema
        aurora_tool = tools[1]
        assert 'input_schema' in aurora_tool
        assert 'required' in aurora_tool['input_schema']
        assert 'sql_query' in aurora_tool['input_schema']['required']
        
    @patch('bedrock_client.get_bedrock_client')
    def test_invoke_bedrock_success(self, mock_get_client):
        """Test successful Bedrock invocation"""
        # Mock Bedrock response with tool calls
        mock_response = {
            'body': MagicMock()
        }
        mock_response['body'].read.return_value = json.dumps({
            'content': [
                {
                    'type': 'tool_use',
                    'id': 'tool_123',
                    'name': 'query_dynamodb',
                    'input': {'filter_expression': '', 'limit': 100}
                }
            ],
            'stop_reason': 'tool_use'
        }).encode('utf-8')
        
        mock_client = Mock()
        mock_client.invoke_model.return_value = mock_response
        mock_get_client.return_value = mock_client
        
        # Invoke Bedrock
        result = bedrock_client.invoke_bedrock(
            query=self.test_query,
            user_id=self.test_user_id,
            scoped=True
        )
        
        # Verify result
        assert 'content' in result
        assert result['stop_reason'] == 'tool_use'
        
        # Verify client was called correctly
        mock_client.invoke_model.assert_called_once()
        call_args = mock_client.invoke_model.call_args
        assert 'modelId' in call_args.kwargs
        assert 'body' in call_args.kwargs
        
        # Verify request body structure
        request_body = json.loads(call_args.kwargs['body'])
        assert request_body['temperature'] == 0.0
        assert request_body['max_tokens'] == 2048
        assert len(request_body['tools']) == 2
        
    @patch('bedrock_client.get_bedrock_client')
    def test_invoke_bedrock_refusal_retry(self, mock_get_client):
        """Test refusal handling with retry logic"""
        # Mock client that refuses first time, then succeeds
        mock_client = Mock()
        
        # First call: refusal (end_turn with zero tool calls)
        refusal_response = {
            'body': MagicMock()
        }
        refusal_response['body'].read.return_value = json.dumps({
            'content': [
                {
                    'type': 'text',
                    'text': 'I cannot help with that'
                }
            ],
            'stop_reason': 'end_turn'
        }).encode('utf-8')
        
        # Second call: success with tool calls
        success_response = {
            'body': MagicMock()
        }
        success_response['body'].read.return_value = json.dumps({
            'content': [
                {
                    'type': 'tool_use',
                    'id': 'tool_456',
                    'name': 'query_dynamodb',
                    'input': {'filter_expression': '', 'limit': 100}
                }
            ],
            'stop_reason': 'tool_use'
        }).encode('utf-8')
        
        mock_client.invoke_model.side_effect = [refusal_response, success_response]
        mock_get_client.return_value = mock_client
        
        # Invoke Bedrock - should succeed after retry
        result = bedrock_client.invoke_bedrock(
            query=self.test_query,
            user_id=self.test_user_id,
            scoped=True
        )
        
        # Verify success
        assert 'content' in result
        assert result['stop_reason'] == 'tool_use'
        
        # Verify retry occurred
        assert mock_client.invoke_model.call_count == 2
        
        # Verify second call used simplified prompt
        second_call_args = mock_client.invoke_model.call_args_list[1]
        request_body = json.loads(second_call_args.kwargs['body'])
        assert request_body['system'] == "Call query_dynamodb and query_aurora tools."
        
    @patch('bedrock_client.get_bedrock_client')
    def test_invoke_bedrock_persistent_refusal(self, mock_get_client):
        """Test handling of persistent refusal after retry"""
        # Mock client that refuses both times
        mock_client = Mock()
        
        refusal_response = {
            'body': MagicMock()
        }
        refusal_response['body'].read.return_value = json.dumps({
            'content': [
                {
                    'type': 'text',
                    'text': 'I cannot help with that'
                }
            ],
            'stop_reason': 'end_turn'
        }).encode('utf-8')
        
        mock_client.invoke_model.return_value = refusal_response
        mock_get_client.return_value = mock_client
        
        # Invoke Bedrock - should return response even after failed retry
        result = bedrock_client.invoke_bedrock(
            query=self.test_query,
            user_id=self.test_user_id,
            scoped=True
        )
        
        # Verify response is returned (not exception)
        assert 'content' in result
        assert result['stop_reason'] == 'end_turn'
        
        # Verify retry occurred
        assert mock_client.invoke_model.call_count == 2
        
    @patch('bedrock_client.get_bedrock_client')
    @patch('bedrock_client.time.sleep')  # Mock sleep to speed up test
    def test_invoke_bedrock_retry_on_throttling(self, mock_sleep, mock_get_client):
        """Test retry logic for ThrottlingException"""
        # Mock client that fails twice then succeeds
        mock_client = Mock()
        
        # First two calls raise ThrottlingException
        throttling_error = ClientError(
            {
                'Error': {
                    'Code': 'ThrottlingException',
                    'Message': 'Rate exceeded'
                }
            },
            'InvokeModel'
        )
        
        # Third call succeeds
        mock_response = {
            'body': MagicMock()
        }
        mock_response['body'].read.return_value = json.dumps({
            'content': [{'type': 'text', 'text': 'Success'}],
            'stop_reason': 'end_turn'
        }).encode('utf-8')
        
        mock_client.invoke_model.side_effect = [
            throttling_error,
            throttling_error,
            mock_response
        ]
        mock_get_client.return_value = mock_client
        
        # Invoke Bedrock - should succeed after retries
        result = bedrock_client.invoke_bedrock(
            query=self.test_query,
            user_id=self.test_user_id,
            scoped=True
        )
        
        # Verify success
        assert 'content' in result
        assert result['stop_reason'] == 'end_turn'
        
        # Verify retry attempts
        assert mock_client.invoke_model.call_count == 3
        assert mock_sleep.call_count == 2  # Two retries
        
    @patch('bedrock_client.get_bedrock_client')
    @patch('bedrock_client.time.sleep')
    def test_invoke_bedrock_exhausted_retries(self, mock_sleep, mock_get_client):
        """Test that retries are exhausted and exception is raised"""
        # Mock client that always fails
        mock_client = Mock()
        
        throttling_error = ClientError(
            {
                'Error': {
                    'Code': 'ThrottlingException',
                    'Message': 'Rate exceeded'
                }
            },
            'InvokeModel'
        )
        
        mock_client.invoke_model.side_effect = throttling_error
        mock_get_client.return_value = mock_client
        
        # Invoke Bedrock - should raise after max retries
        with pytest.raises(ClientError) as exc_info:
            bedrock_client.invoke_bedrock(
                query=self.test_query,
                user_id=self.test_user_id,
                scoped=True
            )
        
        # Verify exception
        assert exc_info.value.response['Error']['Code'] == 'ThrottlingException'
        
        # Verify retry attempts
        assert mock_client.invoke_model.call_count == bedrock_client.MAX_RETRIES
        
    @patch('bedrock_client.get_bedrock_client')
    def test_invoke_bedrock_non_retryable_error(self, mock_get_client):
        """Test that non-retryable errors are raised immediately"""
        # Mock client that raises ValidationException
        mock_client = Mock()
        
        validation_error = ClientError(
            {
                'Error': {
                    'Code': 'ValidationException',
                    'Message': 'Invalid request'
                }
            },
            'InvokeModel'
        )
        
        mock_client.invoke_model.side_effect = validation_error
        mock_get_client.return_value = mock_client
        
        # Invoke Bedrock - should raise immediately without retries
        with pytest.raises(ClientError) as exc_info:
            bedrock_client.invoke_bedrock(
                query=self.test_query,
                user_id=self.test_user_id,
                scoped=True
            )
        
        # Verify exception
        assert exc_info.value.response['Error']['Code'] == 'ValidationException'
        
        # Verify no retries (only one call)
        assert mock_client.invoke_model.call_count == 1
        
    def test_parse_tool_calls(self):
        """Test parsing tool calls from Bedrock response"""
        bedrock_response = {
            'content': [
                {
                    'type': 'text',
                    'text': 'I will query the database'
                },
                {
                    'type': 'tool_use',
                    'id': 'tool_123',
                    'name': 'query_dynamodb',
                    'input': {
                        'filter_expression': 'record_type = :type',
                        'limit': 10
                    }
                }
            ],
            'stop_reason': 'tool_use'
        }
        
        tool_calls = bedrock_client.parse_tool_calls(bedrock_response)
        
        assert len(tool_calls) == 1
        assert tool_calls[0]['id'] == 'tool_123'
        assert tool_calls[0]['name'] == 'query_dynamodb'
        assert tool_calls[0]['input']['limit'] == 10
        
    def test_handle_bedrock_error_throttling(self):
        """Test error handling for throttling exception"""
        error = ClientError(
            {
                'Error': {
                    'Code': 'ThrottlingException',
                    'Message': 'Rate exceeded'
                }
            },
            'InvokeModel'
        )
        
        result = bedrock_client.handle_bedrock_error(error)
        
        assert result['error'] is True
        assert 'busy' in result['message'].lower()
        
    def test_handle_bedrock_error_model_not_ready(self):
        """Test error handling for model not ready exception"""
        error = ClientError(
            {
                'Error': {
                    'Code': 'ModelNotReadyException',
                    'Message': 'Model not available'
                }
            },
            'InvokeModel'
        )
        
        result = bedrock_client.handle_bedrock_error(error)
        
        assert result['error'] is True
        assert 'unavailable' in result['message'].lower()
        
    @patch('bedrock_client.get_bedrock_client')
    def test_invoke_bedrock_with_conversation_history(self, mock_get_client):
        """Test Bedrock invocation with conversation history"""
        # Mock Bedrock response
        mock_response = {
            'body': MagicMock()
        }
        mock_response['body'].read.return_value = json.dumps({
            'content': [{'type': 'text', 'text': 'Response'}],
            'stop_reason': 'end_turn'
        }).encode('utf-8')
        
        mock_client = Mock()
        mock_client.invoke_model.return_value = mock_response
        mock_get_client.return_value = mock_client
        
        # Conversation history
        history = [
            {'role': 'user', 'content': 'Previous query'},
            {'role': 'assistant', 'content': 'Previous response'}
        ]
        
        # Invoke Bedrock with history
        result = bedrock_client.invoke_bedrock(
            query=self.test_query,
            user_id=self.test_user_id,
            scoped=True,
            conversation_history=history
        )
        
        # Verify request includes history
        call_args = mock_client.invoke_model.call_args
        request_body = json.loads(call_args.kwargs['body'])
        
        assert len(request_body['messages']) == 3  # 2 history + 1 new
        assert request_body['messages'][0]['content'] == 'Previous query'
        assert request_body['messages'][2]['content'] == self.test_query


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
