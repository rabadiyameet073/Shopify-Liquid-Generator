import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from services.editor_chat_service import is_conversational, modify_code_with_chat
from services.image_description import describe_image


def test_is_conversational():
    # Greetings
    assert is_conversational("hello") is True
    assert is_conversational("hi!") is True
    assert is_conversational("hey there") is True
    assert is_conversational("how are you?") is True
    
    # General queries / help
    assert is_conversational("help me") is True
    assert is_conversational("what is this project?") is True
    assert is_conversational("how does this work?") is True
    
    # Small talk / short feedback
    assert is_conversational("thanks!") is True
    assert is_conversational("ok cool") is True
    
    # Coding / edit requests
    assert is_conversational("make the button red") is False
    assert is_conversational("modify the heading font size to 24px") is False
    assert is_conversational("change background color of the header") is False
    assert is_conversational("create a new custom text section") is False
    assert is_conversational("add schema settings for social media links") is False


@pytest.mark.asyncio
@patch("services.editor_chat_service._huggingface_chat_reply")
@patch("services.editor_chat_service._gemini_code_patch")
async def test_modify_code_with_chat_conversational(mock_gemini_patch, mock_hf_reply):
    mock_hf_reply.return_value = ("Hello! How can I help you today?", 10, 20)
    
    files = {"sections/hero.liquid": "content"}
    active_file = "sections/hero.liquid"
    instruction = "hello"
    
    updated, message, in_tok, out_tok = await modify_code_with_chat(
        files, active_file, instruction
    )
    
    # Assert gemini code patch was NOT called for conversational greetings
    mock_gemini_patch.assert_not_called()
    mock_hf_reply.assert_called_once_with(instruction, active_file, ["sections/hero.liquid"], is_conversational=True)
    assert updated == {}
    assert message == "Hello! How can I help you today?"
    assert in_tok == 10
    assert out_tok == 20


@pytest.mark.asyncio
@patch("services.image_description._huggingface_describe_image")
async def test_describe_image_huggingface_no_fallback(mock_hf_describe):
    mock_hf_describe.side_effect = Exception("HF failure")
    
    with patch("services.image_description.settings") as mock_settings:
        mock_settings.IMAGE_DESC_PROVIDER = "huggingface"
        mock_settings.IMAGE_DESC_MODEL = "Salesforce/blip2-opt-2.7b"
        
        # Verify that it propagates the HF error directly and does not fall back to Gemini/OpenAI
        with pytest.raises(Exception, match="HF failure"):
            await describe_image(
                component_image=b"fake-image-bytes",
                section_image=None
            )
        
        mock_hf_describe.assert_called_once()
