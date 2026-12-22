from PIL import Image
import numpy as np
import cv2

def draw_bounding_boxes(image, boxes, labels, colors, normalize_label=None):
    # Ensure the image is in RGB format
    if isinstance(image, Image.Image):
        image = image.convert("RGB")
        res_image = np.array(image)
    else:
        res_image = np.array(image)
        if len(res_image.shape) == 2:
            res_image = cv2.cvtColor(res_image, cv2.COLOR_GRAY2RGB)
        elif res_image.shape[2] == 1:
            res_image = cv2.cvtColor(res_image, cv2.COLOR_GRAY2RGB)
    
    # Convert to BGR for OpenCV drawing
    res_image = cv2.cvtColor(res_image, cv2.COLOR_RGB2BGR)
    height, width, _ = res_image.shape

    for box in boxes:
        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        label_idx = int(box.cls)
        confidence = float(box.conf)

        raw_label = labels[label_idx]
        display_label = normalize_label(raw_label) if normalize_label else raw_label
        label = f"{display_label}: {confidence:.2f}"
        color = colors[label_idx][::-1]

        font_scale = max(0.6, min(width, height) / 600)
        font_thickness = max(2, min(width, height) // 250)
        box_thickness = max(3, min(width, height) // 200)

        x1 = max(0, min(x1, width - 1))
        y1 = max(0, min(y1, height - 1))
        x2 = max(0, min(x2, width - 1))
        y2 = max(0, min(y2, height - 1))
        cv2.rectangle(res_image, (x1, y1), (x2, y2), color=color, thickness=box_thickness)

        (text_width, text_height), baseline = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_thickness
        )
        padding = max(4, font_thickness * 2)
        label_top = y1 if y1 < text_height + baseline + padding * 2 else y1 - text_height - baseline - padding * 2
        label_top = max(0, min(label_top, height - text_height - baseline - padding * 2))
        label_left = max(0, min(x1, width - text_width - padding * 2))
        label_bottom = min(height - 1, label_top + text_height + baseline + padding * 2)
        label_right = min(width - 1, label_left + text_width + padding * 2)

        cv2.rectangle(
            res_image,
            (label_left, label_top),
            (label_right, label_bottom),
            color=color,
            thickness=-1,
        )
        cv2.putText(
            res_image,
            label,
            (label_left + padding, label_bottom - baseline - padding),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            (255, 255, 255),
            font_thickness,
            lineType=cv2.LINE_AA,
        )

    # Convert back to RGB for Streamlit display
    res_image = cv2.cvtColor(res_image, cv2.COLOR_BGR2RGB)
    return res_image