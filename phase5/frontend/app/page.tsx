import Link from 'next/link';
import { CheckCircle, MessageSquare, Cloud, Shield } from 'lucide-react';

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-blue-50 to-white dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-16">
        {/* Hero Section */}
        <div className="text-center mb-16">
          <h1 className="text-5xl font-bold text-gray-900 dark:text-white mb-6">
            Todo Cloud
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300 mb-8 max-w-2xl mx-auto">
            Advanced task management with AI-powered chat, real-time sync, and
            cloud-native deployment.
          </p>
          <div className="flex gap-4 justify-center">
            <Link
              href="/auth/login"
              className="px-6 py-3 bg-primary text-white rounded-lg font-medium hover:bg-blue-600 transition"
            >
              Get Started
            </Link>
            <Link
              href="/auth/register"
              className="px-6 py-3 bg-white text-gray-900 border border-gray-300 rounded-lg font-medium hover:bg-gray-50 transition"
            >
              Sign Up
            </Link>
          </div>
        </div>

        {/* Features Grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8 mt-16">
          <FeatureCard
            icon={<CheckCircle className="w-8 h-8 text-blue-500" />}
            title="Advanced Tasks"
            description="Priorities, due dates, tags, categories, and recurring tasks."
          />
          <FeatureCard
            icon={<MessageSquare className="w-8 h-8 text-green-500" />}
            title="AI Chatbot"
            description="Natural language task management with Claude AI."
          />
          <FeatureCard
            icon={<Cloud className="w-8 h-8 text-purple-500" />}
            title="Cloud Native"
            description="Kubernetes deployment with auto-scaling and high availability."
          />
          <FeatureCard
            icon={<Shield className="w-8 h-8 text-orange-500" />}
            title="Secure"
            description="SSL/TLS encryption, JWT auth, and audit logging."
          />
        </div>
      </div>
    </main>
  );
}

function FeatureCard({
  icon,
  title,
  description,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
}) {
  return (
    <div className="p-6 bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700">
      <div className="mb-4">{icon}</div>
      <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
        {title}
      </h3>
      <p className="text-gray-600 dark:text-gray-300">{description}</p>
    </div>
  );
}
