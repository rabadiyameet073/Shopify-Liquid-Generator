import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from services.llm_factory import LLMFactory, HuggingFaceEndpointWrapper
from services.editor_chat_service import _huggingface_chat_reply

def test_wrapper_initialization():
    wrapper = HuggingFaceEndpointWrapper(
        model_name="HuggingFaceH4/zephyr-7b-beta",
        huggingfacehub_api_token="test-token",
        temperature=0.5
    )
    assert wrapper.model_name == "HuggingFaceH4/zephyr-7b-beta"
    assert wrapper.huggingfacehub_api_token == "test-token"
    assert wrapper.temperature == 0.5
    assert wrapper._llm_type == "huggingface_hub_inference"

@patch("services.llm_factory.InferenceClient")
def test_wrapper_call_chat_success(mock_client_class):
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client
    
    mock_message = MagicMock()
    mock_message.content = "Hello from HF!"
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    
    mock_client.chat.completions.create.return_value = mock_response

    wrapper = HuggingFaceEndpointWrapper(
        model_name="HuggingFaceH4/zephyr-7b-beta",
        huggingfacehub_api_token="test-token"
    )
    
    res = wrapper._call("Prompt")
    assert res == "Hello from HF!"
    mock_client.chat.completions.create.assert_called_once_with(
        model="HuggingFaceH4/zephyr-7b-beta",
        messages=[{"role": "user", "content": "Prompt"}],
        temperature=0.7,
        max_tokens=2048
    )

@patch("services.llm_factory.InferenceClient")
def test_wrapper_call_fallback(mock_client_class):
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client
    
    # Force exception on chat.completions to test text_generation fallback
    mock_client.chat.completions.create.side_effect = Exception("Not supported")
    mock_client.text_generation.return_value = "Fallback text"

    wrapper = HuggingFaceEndpointWrapper(
        model_name="HuggingFaceH4/zephyr-7b-beta",
        huggingfacehub_api_token="test-token"
    )
    
    res = wrapper._call("Prompt")
    assert res == "Fallback text"
    mock_client.text_generation.assert_called_once_with("Prompt", temperature=0.7, max_new_tokens=2048)

@pytest.mark.asyncio
@patch("services.llm_factory.AsyncInferenceClient")
async def test_wrapper_acall_chat_success(mock_async_client_class):
    mock_client = MagicMock()
    mock_async_client_class.return_value = mock_client
    
    mock_message = MagicMock()
    mock_message.content = "Async Hello!"
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    
    mock_client.chat.completions.create = AsyncMock(return_value=mock_response)

    wrapper = HuggingFaceEndpointWrapper(
        model_name="HuggingFaceH4/zephyr-7b-beta",
        huggingfacehub_api_token="test-token"
    )
    
    res = await wrapper._acall("Prompt")
    assert res == "Async Hello!"

@pytest.mark.asyncio
@patch("services.llm_factory.LLMFactory.get_chat_model")
async def test_huggingface_chat_reply_formatting(mock_get_chat_model):
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = "Assistant: Understood. I will do that."
    mock_get_chat_model.return_value = mock_llm

    with patch("services.editor_chat_service.settings") as mock_settings:
        mock_settings.EDITOR_CHAT_PROVIDER = "huggingface"
        mock_settings.EDITOR_CHAT_MODEL = "HuggingFaceH4/zephyr-7b-beta"
        
        reply, in_tok, out_tok = await _huggingface_chat_reply(
            instruction="Make the button red",
            active_file="sections/header.liquid",
            file_paths=["sections/header.liquid", "assets/theme.css"]
        )
        
        assert "Understood" in reply
        # Verify custom prompt formatting string was sent
        mock_llm.ainvoke.assert_called_once()
        call_arg = mock_llm.ainvoke.call_args[0][0]
        assert isinstance(call_arg, list)
        assert len(call_arg) == 2
        assert "Shopify theme coding assistant" in call_arg[0].content
        assert "Make the button red" in call_arg[1].content
