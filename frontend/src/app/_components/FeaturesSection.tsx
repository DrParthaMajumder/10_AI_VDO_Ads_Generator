import { MessageSquare, Zap, PiggyBank } from "lucide-react";

const features = [
  {
    icon: MessageSquare,
    title: "No back and forth",
    description: "No endless communication with creators. Just input your text and go.",
    iconClass: "text-blue-400"
  },
  {
    icon: Zap,
    title: "Lightning fast",
    description: "Get your AI video ads in seconds with state-of-the-art technology.",
    iconClass: "text-yellow-400"
  },
  {
    icon: PiggyBank,
    title: "Cost effective",
    description: "Produce professional ads for a fraction of traditional costs.",
    iconClass: "text-green-400"
  },
];

export default function FeaturesSection() {
  return (
    <section className="w-full max-w-6xl px-4 py-20 flex flex-col items-center">
      <h2 className="text-3xl md:text-4xl font-bold text-white text-center mb-16">
        Say goodbye to time-consuming and costly video ad production:
      </h2>
      <div className="w-full flex flex-col md:flex-row gap-8 md:gap-6 justify-center items-stretch">
        {features.map((feature) => (
          <div
            key={feature.title}
            className="flex-1 flex flex-col items-center bg-[#23262F] rounded-xl shadow-md p-8 border border-[#23262F]/60 hover:bg-[#282b34] transition-all duration-200 min-w-[220px] max-w-sm mx-auto"
          >
            <feature.icon className={`w-10 h-10 mb-4 ${feature.iconClass}`} />
            <h3 className="font-bold text-xl text-white mb-2 text-center">{feature.title}</h3>
            <p className="text-gray-400 text-base text-center">{feature.description}</p>
          </div>
        ))}
      </div>
    </section>
  );
}


