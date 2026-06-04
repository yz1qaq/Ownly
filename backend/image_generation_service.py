import json
import logging
import os
from collections.abc import Mapping
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen

import dashscope
from dashscope import MultiModalConversation
from dotenv import load_dotenv
from fastapi import HTTPException

from config import GENERATED_DIR, PROMPT_DIR


logger = logging.getLogger("ownly.image_generation")

STYLE_LABELS = {
    "beads": "拼豆风",
}


class ImageGenerationService:
    def __init__(self):
        load_dotenv(Path(__file__).resolve().parent / ".env")
        dashscope.base_http_api_url = "https://dashscope.aliyuncs.com/api/v1"
        self.api_key = os.getenv("DASHSCOPE_API_KEY")

        logger.info(
            "DashScope image generation service initialized api_key_configured=%s",
            bool(self.api_key),
        )

    def generate_item_image(
        self,
        image_key,
        item_name,
        source_image_file,
        style,
        output_dir=GENERATED_DIR,
        public_prefix="/generated",
    ):
        if style not in STYLE_LABELS:
            raise HTTPException(status_code=400, detail="暂不支持该生成风格")

        if not self.api_key:
            raise HTTPException(status_code=500, detail="后端未配置 DASHSCOPE_API_KEY")

        prompt = self.build_prompt(item_name=item_name, style=style)

        example_image = self.get_example_image_path(style)

        full_prompt = self.build_full_prompt(
            item_name=item_name,
            style=style,
            prompt=prompt,
            has_example_image=example_image is not None,
        )

        content = [
            {"image": Path(source_image_file).resolve().as_uri()},
        ]

        if example_image:
            content.append({"image": example_image.resolve().as_uri()})

        # qwen-image-2.0 多图模式要求 content 中只能有一个 text item
        content.append({"text": full_prompt})

        logger.info(
            "calling DashScope image_key=%s item_name=%s style=%s example_image=%s",
            image_key,
            item_name,
            style,
            example_image,
        )

        response = MultiModalConversation.call(
            api_key=self.api_key,
            model="qwen-image-2.0",
            messages=[
                {
                    "role": "user",
                    "content": content,
                }
            ],
            result_format="message",
            stream=False,
            n=1,
            watermark=False,
            negative_prompt=self.build_negative_prompt(style),
        )

        image_url = self.extract_image_url(response)

        logger.info(
            "DashScope returned image url image_key=%s url=%s",
            image_key,
            image_url,
        )

        generated_path = self.download_generated_image(
            image_key=image_key,
            item_name=item_name,
            style=style,
            image_url=image_url,
            output_dir=output_dir,
            public_prefix=public_prefix,
        )

        return {
            "path": generated_path,
            "prompt": full_prompt,
            "raw_response": self.safe_response_json(response),
        }

    def build_prompt(self, item_name, style):
        prompt_path = PROMPT_DIR / f"{style}.txt"

        if not prompt_path.exists():
            raise HTTPException(status_code=500, detail=f"未找到对应风格提示词：{prompt_path}")

        logger.info("loaded prompt style=%s path=%s", style, prompt_path)

        template = prompt_path.read_text(encoding="utf-8").strip()

        return (
            f"物品名称：{item_name}\n"
            f"目标风格：{STYLE_LABELS[style]}\n\n"
            f"{template}"
        )

    def build_full_prompt(self, item_name, style, prompt, has_example_image):
        if has_example_image:
            image_instruction = (
                "下面会提供两张图片：\n"
                "第一张图片是用户上传的原始物品照片，请识别其中的物品主体。\n"
                f"第二张图片是 Ownly 的 one-shot {STYLE_LABELS[style]}参考图，"
                "请参考它的材质质感、构图方式、俯视角度、干净背景、柔和光影和整体视觉风格。\n\n"
                "请注意：第二张图片只作为风格参考，不要复制其中的具体物品、底座、文字或装饰元素。\n"
                "最终生成图必须以第一张图片中的物品为主体。\n\n"
            )
        else:
            image_instruction = (
                "下面会提供一张图片：\n"
                "这张图片是用户上传的原始物品照片，请识别其中的物品主体，"
                f"并将其转换为 Ownly 统一风格的{STYLE_LABELS[style]}物品展示图。\n\n"
            )

        generation_instruction = (
            "重要约束：\n"
            "- 画面中只能出现用户上传图片中的物品主体。\n"
            "- 不要生成文字、说明、标题、铭牌、水印、人物或额外道具。\n"
            "- 不要生成展柜、玻璃罩、复杂底座或博物馆场景。\n"
            "- 输出应是适合物品卡片使用的干净单物体展示图。\n\n"
        )

        return image_instruction + generation_instruction + prompt

    def get_example_image_path(self, style):
        """
        one-shot 风格参考图路径。

        推荐目录：
        backend/example/beads.png

        兼容旧路径：
        backend/example/image.png
        """
        base_dir = Path(__file__).resolve().parent
        example_dir = base_dir / "example"

        candidates = [
            example_dir / f"{style}.png",
            example_dir / f"{style}.jpg",
            example_dir / f"{style}.jpeg",
        ]

        # 兼容你之前的 example/image.png
        if style == "beads":
            candidates.extend(
                [
                    example_dir / "image.png",
                    example_dir / "image.jpg",
                    example_dir / "image.jpeg",
                ]
            )

        for path in candidates:
            if path.exists():
                return path

        logger.warning(
            "example image not found style=%s searched=%s",
            style,
            [str(path) for path in candidates],
        )

        return None

    def build_negative_prompt(self, style):
        common_negative = (
            "文字，字幕，说明文字，标题，铭牌，价格牌，水印，二维码，人物，人手，脸，"
            "展柜，玻璃罩，复杂底座，博物馆场景，房间背景，桌面杂物，包装盒，说明书，"
            "线缆，充电器，额外配件，多余道具，杂乱背景，真实照片风格，低清晰度，"
            "主体变形，主体残缺，主体被裁切，透视错误，颜色错误，过度卡通化，"
            "新增品牌标识，新增Logo，错误Logo"
        )

        style_negative = "乐高积木风，真实3D塑料积木，复杂机械结构，玻璃展台，厚重底座"

        return f"{common_negative}，{style_negative}".strip("，")

    def extract_image_url(self, response):
        payload = self.response_to_plain(response)
        logger.info("DashScope response payload=%s", self.safe_response_json(payload))

        candidates = self.walk_for_image_urls(payload)
        if candidates:
            return candidates[0]

        code = self.find_first_key(payload, "code")
        message = self.find_first_key(payload, "message")

        if code or message:
            raise HTTPException(
                status_code=502,
                detail=f"图片生成服务未返回图片地址：{code or ''} {message or ''}".strip(),
            )

        raise HTTPException(status_code=502, detail="图片生成服务未返回图片地址")

    def walk_for_image_urls(self, value):
        urls = []

        if isinstance(value, Mapping):
            for key, child in value.items():
                if (
                    key in {"image", "url"}
                    and isinstance(child, str)
                    and child.startswith(("http://", "https://"))
                ):
                    urls.append(child)
                else:
                    urls.extend(self.walk_for_image_urls(child))

        elif isinstance(value, list):
            for child in value:
                urls.extend(self.walk_for_image_urls(child))

        return urls

    def download_generated_image(
        self,
        image_key,
        item_name,
        style,
        image_url,
        output_dir,
        public_prefix,
    ):
        output_dir.mkdir(parents=True, exist_ok=True)

        suffix = Path(urlparse(image_url).path).suffix or ".png"
        safe_name = safe_filename(item_name)
        filename = f"{image_key}_{safe_name}_{style}{suffix}"
        target = output_dir / filename

        with urlopen(image_url, timeout=120) as response:
            content = response.read()
            target.write_bytes(content)

        logger.info(
            "downloaded generated image public_path=%s file_path=%s size=%s",
            f"{public_prefix}/{filename}",
            target,
            len(content),
        )

        return f"{public_prefix}/{filename}"

    def safe_response_json(self, response):
        try:
            return json.dumps(
                self.response_to_plain(response),
                ensure_ascii=False,
                default=str,
            )
        except Exception:
            return str(response)

    def response_to_plain(self, value):
        if isinstance(value, Mapping):
            return {
                key: self.response_to_plain(child)
                for key, child in value.items()
            }

        if isinstance(value, list):
            return [self.response_to_plain(child) for child in value]

        if isinstance(value, tuple):
            return [self.response_to_plain(child) for child in value]

        if hasattr(value, "__dict__") and not isinstance(value, (str, bytes)):
            return {
                key: self.response_to_plain(child)
                for key, child in vars(value).items()
                if not key.startswith("_")
            }

        return value

    def find_first_key(self, value, target_key):
        if isinstance(value, Mapping):
            if target_key in value:
                return value[target_key]

            for child in value.values():
                found = self.find_first_key(child, target_key)
                if found:
                    return found

        elif isinstance(value, list):
            for child in value:
                found = self.find_first_key(child, target_key)
                if found:
                    return found

        return None


def safe_filename(value):
    import re

    return re.sub(r"[^\w\u4e00-\u9fff-]+", "_", value).strip("_") or "item"


image_generation_service = ImageGenerationService()
