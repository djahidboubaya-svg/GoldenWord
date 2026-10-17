import { motion, useMotionValue, useTransform, useMotionValueEvent } from "framer-motion";
import { useEffect, useState } from "react";

const SwipeAction = ({ onConfirm, onReject }: { onConfirm: () => void; onReject: () => void }) => {
  const x = useMotionValue(0);
  const background = useTransform(x, [-120, 0, 120], ["#ffe6e6", "#f0f0f0", "#e6ffe6"]);
  const boxShadow = useTransform(x, [-120, 0, 120], [
    "0 0 20px rgba(255,0,0,0.4)",
    "0 0 10px rgba(0,0,0,0.2)",
    "0 0 20px rgba(0,128,0,0.4)"
  ]);

  const [iconChar, setIconChar] = useState("⏺️");
  const [iconColor, setIconColor] = useState("#666");

  // ⏺️ تحديث الأيقونة واللون مباشرة عند تغيّر x
  useMotionValueEvent(x, "change", (latest) => {
    if (latest <= -80) {
      setIconChar("❌");
      setIconColor("red");
    } else if (latest < 0) {
      setIconChar("⬅️");
      setIconColor("#d9534f");
    } else if (latest > 80) {
      setIconChar("✅");
      setIconColor("green");
    } else if (latest > 0) {
      setIconChar("➡️");
      setIconColor("#5cb85c");
    } else {
      setIconChar("⏺️");
      setIconColor("#666");
    }
  });

  // تنفيذ التأكيد أو الرفض عند تجاوز الحد
  useEffect(() => {
    const unsubscribe = x.on("change", (latest) => {
      if (latest >= 100) {
        onConfirm();
        x.set(0);
      } else if (latest <= -100) {
        onReject();
        x.set(0);
      }
    });
    return () => unsubscribe();
  }, [x, onConfirm, onReject]);

  return (
    <motion.div
      style={{
        width: "320px",
        height: "60px",
        borderRadius: "30px",
        margin: "30px auto",
        background,
        position: "relative",
        border: "2px solid #ccc",
        overflow: "hidden",
        display: "flex",
        alignItems: "center",
        justifyContent: "center"
      }}
    >
      {/* توجيهات نصية */}
      <span
        style={{
          position: "absolute",
          left: "20px",
          color: "#d9534f",
          fontWeight: "bold"
        }}
      >
        رفض
      </span>
      <span
        style={{
          position: "absolute",
          right: "20px",
          color: "#5cb85c",
          fontWeight: "bold"
        }}
      >
        تأكيد
      </span>

      {/* الكرة */}
      <motion.div
        drag="x"
        dragConstraints={{ left: -120, right: 120 }}
        style={{
          width: "50px",
          height: "50px",
          borderRadius: "25px",
          background: "#fff",
          position: "absolute",
          boxShadow,
          x,
          cursor: "grab",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: "24px",
          fontWeight: "bold",
          color: iconColor
        }}
        whileTap={{ scale: 1.1 }}
      >
        {iconChar}
      </motion.div>
    </motion.div>
  );
};

export default SwipeAction;
