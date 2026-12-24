export interface Page {
  number: number;
  content: string;
  imageUrl?: string;
  imageDescription?: string;
}

export interface Story {
  id: string;
  title: string;
  subtitle?: string;
  summary?: string;
  empireId: string;
  pages: Page[];
  pageCount?: number;
  estimatedReadTimeMin?: number;
  imageUrls?: string[];
  coverImageUrl?: string | null;
  qaScore?: number;
  qaPassed?: boolean;
  generationStatus?: string;
  createdAt?: string;
  /** Model-authored opening questions for the reader Q&A owl. */
  readerQaStarters?: string[];
}

/** One line of the story index: enough to find a story by name. */
export interface StoryIndexEntry {
  id: string;
  empireId: string;
  title: string;
  subtitle?: string | null;
  genreTags?: string[];
}

export interface Empire {
  id: string;
  name: string;
  region: string;
  timePeriod?: string;
  description?: string;
  overview?: string;
  color?: string;
  icon?: string;
  imageUrl?: string;
  coverImageUrl?: string;
  storyCount?: number;
  publishedStoryCount?: number;
}
