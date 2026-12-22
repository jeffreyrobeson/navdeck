'use client';

import { useCallback, useEffect, useState } from 'react';
import { CARD_LAYOUT_KEY, type CardLayout } from '@/lib/card-layout';

/**
 * 卡片横排 / 竖排切换。
 * 布局通过 html[data-card-layout] 驱动 CSS，工具栏按钮与偏好保持同步。
 */
export function useCardLayout() {
  // SSR 与首帧统一按横排渲染；挂载后读取真实偏好（inline script 已提前设置 DOM 属性）
  const [layout, setLayout] = useState<CardLayout>('vertical');

  useEffect(() => {
    try {
      setLayout(
        localStorage.getItem(CARD_LAYOUT_KEY) === 'horizontal'
          ? 'horizontal'
          : 'vertical',
      );
    } catch {}
  }, []);

  const toggle = useCallback(() => {
    setLayout((previous) => {
      const next: CardLayout =
        previous === 'vertical' ? 'horizontal' : 'vertical';
      try {
        localStorage.setItem(CARD_LAYOUT_KEY, next);
      } catch {}
      document.documentElement.dataset.cardLayout = next;
      return next;
    });
  }, []);

  return { layout, toggle };
}
