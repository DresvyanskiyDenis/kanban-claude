import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

if (typeof window !== 'undefined') {
  gsap.registerPlugin(ScrollTrigger);
}

/**
 * Initialize reveal-on-scroll animations for elements with data-animate attribute
 *
 * Usage in components:
 * <div data-animate="fade-up">Content</div>
 */
export function initRevealOnScroll() {
  if (typeof window === 'undefined') return;

  const animatedElements = document.querySelectorAll('[data-animate]');

  animatedElements.forEach((element) => {
    const animationType = element.getAttribute('data-animate') || 'fade-up';

    let animationProps: gsap.TweenVars = {
      opacity: 0,
      y: 30,
    };

    switch (animationType) {
      case 'fade-up':
        animationProps = { opacity: 0, y: 30 };
        break;
      case 'fade-down':
        animationProps = { opacity: 0, y: -30 };
        break;
      case 'fade-left':
        animationProps = { opacity: 0, x: 30 };
        break;
      case 'fade-right':
        animationProps = { opacity: 0, x: -30 };
        break;
      case 'fade':
        animationProps = { opacity: 0 };
        break;
      case 'scale':
        animationProps = { opacity: 0, scale: 0.95 };
        break;
    }

    gsap.from(element, {
      ...animationProps,
      duration: 0.8,
      ease: 'power2.out',
      scrollTrigger: {
        trigger: element,
        start: 'top 85%',
        toggleActions: 'play none none none',
      },
    });
  });
}

/**
 * Initialize stagger animations for groups of elements
 *
 * Usage:
 * <div data-stagger-parent>
 *   <div data-stagger-child>Item 1</div>
 *   <div data-stagger-child>Item 2</div>
 * </div>
 */
export function initStaggerAnimations() {
  if (typeof window === 'undefined') return;

  const staggerParents = document.querySelectorAll('[data-stagger-parent]');

  staggerParents.forEach((parent) => {
    const children = parent.querySelectorAll('[data-stagger-child]');

    gsap.from(children, {
      opacity: 0,
      y: 20,
      duration: 0.6,
      stagger: 0.1,
      ease: 'power2.out',
      scrollTrigger: {
        trigger: parent,
        start: 'top 85%',
        toggleActions: 'play none none none',
      },
    });
  });
}

/**
 * Initialize all animations
 * Call this from a script tag in your layout or page
 */
export function initAnimations() {
  if (typeof window === 'undefined') return;

  initRevealOnScroll();
  initStaggerAnimations();
}
