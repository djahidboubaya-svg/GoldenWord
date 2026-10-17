// SwipeResult.tsx
import { motion, useMotionValue, useTransform, animate } from "framer-motion";
import { useEffect } from "react";

interface SwipeResultProps {
  isCorrect: boolean;
  onSwipeEnd: () => void;
}

const SwipeResult: React.FC<SwipeResultProps> = ({ isCorrect, onSwipeEnd }) => {
  const x = useMotionValue(0);
  const background = useTransform(x, [-150, 0, 150], ["#ffcccc", "#f0f0f0", "#ccffcc"]);

  useEffect(() => {
    const animation = animate(x, isCorrect ? 150 : -150, {
      duration: 0.8,
      ease: "easeInOut",
      onComplete: onSwipeEnd
    });

    return () => animation.stop();
  }, [isCorrect]);

  return (
    <motion.div
      className="swipe-result-button"
      style={{
        x,
        background,
        padding: "1rem 2rem",
        borderRadius: "12px",
        color: "#000",
        fontWeight: "bold",
        textAlign: "center",
        width: "fit-content",
        margin: "2rem auto",
        boxShadow: "0 5px 15px rgba(0,0,0,0.2)",
        cursor: "pointer"
      }}
    >
      {isCorrect ? "✔️ السعر صحيح" : "❌ السعر خاطئ"}
    </motion.div>
  );
};

export default SwipeResult;
