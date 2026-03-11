import { PlusCircle } from "lucide-react";

const CreateAd = () => {
  return (
    <div className="flex flex-col items-center justify-center h-60 text-center border border-dashed border-gray-200 rounded-lg p-8 bg-gray-50">
      <PlusCircle className="w-12 h-12 mb-2 text-indigo-500" />
      <p className="text-lg font-semibold mb-1">Create a New Ad Video</p>
      <a
        href="/dashboard/createAd"
        className="mt-4 px-6 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-semibold transition text-center"
      >
        + Start Creating
      </a>
      <p className="text-xs text-gray-500 mt-2">Feature coming soon!</p>
    </div>
  );
};

export default CreateAd;
