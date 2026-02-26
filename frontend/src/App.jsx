import { useState, useMemo, useCallback } from 'react';
import Header from './components/Header';
import TopicFilter from './components/TopicFilter';
import TabNav from './components/TabNav';
import DateFilter from './components/DateFilter';
import PaperCard from './components/PaperCard';
import RepoCard from './components/RepoCard';
import NewsCard from './components/NewsCard';
import MilestoneCard from './components/MilestoneCard';
import ReadLaterPanel from './components/ReadLaterPanel';
import RAGPanel from './components/RAGPanel';
import SkeletonCard from './components/SkeletonCard';
import { useDigestData } from './hooks/useDigestData';
import { useReadLater } from './hooks/useReadLater';
import { milestones } from './data/milestones';
import { classifyTopic } from './utils/classifier';

export default function App() {
  const { data, loading, error, lastFetched, refetch } = useDigestData();
  const readLater = useReadLater();
  const [activeTab, setActiveTab] = useState('Papers');
  const [activeTopic, setActiveTopic] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [dateFilter, setDateFilter] = useState('all');

  const getItemDate = useCallback((item) => {
    if (item.published_date) return new Date(item.published_date);
    if (item.created_utc) return new Date(item.created_utc * 1000);
    if (item.year) return new Date(item.year, 0, 1);
    return null;
  }, []);

  const matchesDateFilter = useCallback((item) => {
    if (dateFilter === 'all') return true;
    const itemDate = getItemDate(item);
    if (!itemDate || isNaN(itemDate.getTime())) return dateFilter === 'all';

    const now = new Date();

    if (/^\d{4}$/.test(dateFilter)) {
      return itemDate.getFullYear() === parseInt(dateFilter);
    }

    switch (dateFilter) {
      case 'today': {
        const start = new Date(now.getFullYear(), now.getMonth(), now.getDate());
        return itemDate >= start;
      }
      case 'week': {
        const start = new Date(now);
        start.setDate(start.getDate() - 7);
        return itemDate >= start;
      }
      case 'month': {
        const start = new Date(now);
        start.setMonth(start.getMonth() - 1);
        return itemDate >= start;
      }
      case 'year': {
        return itemDate.getFullYear() === now.getFullYear();
      }
      default:
        return true;
    }
  }, [dateFilter, getItemDate]);

  const filterAll = useCallback((items) => {
    let filtered = items;
    if (activeTopic !== 'All') {
      filtered = filtered.filter((item) => {
        const topic = item.topic || classifyTopic(item.title || '', item.abstract || item.description || '');
        return topic === activeTopic;
      });
    }
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      filtered = filtered.filter((item) => {
        const searchable = [item.title, item.abstract, item.description, item.authors, item.source, item.name, item.full_name]
          .filter(Boolean)
          .join(' ')
          .toLowerCase();
        return searchable.includes(q);
      });
    }
    filtered = filtered.filter(matchesDateFilter);
    return filtered;
  }, [activeTopic, searchQuery, matchesDateFilter]);

  const filteredPapers = useMemo(() => filterAll(data.papers), [data.papers, filterAll]);
  const filteredRepos = useMemo(() => filterAll(data.repos), [data.repos, filterAll]);
  const filteredNews = useMemo(() => filterAll(data.news), [data.news, filterAll]);
  const filteredMilestones = useMemo(() => {
    let items = [...milestones];
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      items = items.filter((m) =>
        [m.title, m.authors, m.whyItMatters, m.category, m.abstract, m.topic].filter(Boolean).join(' ').toLowerCase().includes(q)
      );
    }
    if (activeTopic !== 'All') {
      items = items.filter((m) => {
        if (m.topic === activeTopic) return true;
        const topicMap = {
          'Foundation Models': 'LLMs',
          Architectures: 'ML Research',
          'Training Techniques': 'ML Research',
          Products: 'Products',
        };
        return topicMap[m.category] === activeTopic;
      });
    }
    if (dateFilter !== 'all') {
      if (/^\d{4}$/.test(dateFilter)) {
        items = items.filter((m) => m.year === parseInt(dateFilter));
      } else if (dateFilter === 'year') {
        items = items.filter((m) => m.year === new Date().getFullYear());
      }
    }
    return items;
  }, [searchQuery, activeTopic, dateFilter]);

  const tabCounts = useMemo(() => ({
    papers: filteredPapers.length,
    repos: filteredRepos.length,
    news: filteredNews.length,
    milestones: filteredMilestones.length,
    readLater: readLater.count,
  }), [filteredPapers.length, filteredRepos.length, filteredNews.length, filteredMilestones.length, readLater.count]);

  const stats = {
    papers: data.papers.length,
    repos: data.repos.length,
    news: data.news.length,
  };

  const handleReadLater = (item) => {
    if (readLater.isItemSaved(item.id)) {
      readLater.removeItem(item.id);
    } else {
      readLater.addItem(item);
    }
  };

  const renderContent = () => {
    if (activeTab === 'Ask AI') {
      return <RAGPanel />;
    }

    if (activeTab === 'Read Later') {
      return (
        <ReadLaterPanel
          items={readLater.items}
          onRemove={readLater.removeItem}
          onUpdateNotes={readLater.updateNotes}
          onToggleRead={readLater.toggleRead}
          onExport={readLater.exportItems}
        />
      );
    }

    if (activeTab === 'Milestones') {
      if (filteredMilestones.length === 0) {
        return <EmptyState message="No milestones match your filters." />;
      }
      return (
        <div className="max-w-4xl mx-auto space-y-0">
          {filteredMilestones.map((milestone, i) => (
            <MilestoneCard key={milestone.id} milestone={milestone} index={i} />
          ))}
        </div>
      );
    }

    if (loading) return <SkeletonCard count={6} />;

    if (error) {
      return (
        <div className="text-center py-20">
          <p className="text-red-400 text-lg mb-2">Failed to load digest data</p>
          <p className="text-gray-500 text-sm mb-4">{error}</p>
          <button
            onClick={refetch}
            className="px-4 py-2 bg-[#00d4ff] text-[#0a0e1a] rounded-lg font-medium hover:bg-[#00b8d4] transition-colors"
          >
            Retry
          </button>
        </div>
      );
    }

    if (activeTab === 'Papers') {
      if (filteredPapers.length === 0) return <EmptyState message="No papers match your filters." />;
      return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredPapers.map((paper, i) => (
            <PaperCard
              key={paper.id || i}
              paper={paper}
              index={i}
              onReadLater={() => handleReadLater({ ...paper, type: 'paper' })}
              isSaved={readLater.isItemSaved(paper.id)}
            />
          ))}
        </div>
      );
    }

    if (activeTab === 'GitHub') {
      if (filteredRepos.length === 0) return <EmptyState message="No repos match your filters." />;
      return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredRepos.map((repo, i) => (
            <RepoCard
              key={repo.id || i}
              repo={repo}
              index={i}
              onReadLater={() => handleReadLater({ ...repo, type: 'repo' })}
              isSaved={readLater.isItemSaved(repo.id)}
            />
          ))}
        </div>
      );
    }

    if (activeTab === 'News') {
      if (filteredNews.length === 0) return <EmptyState message="No news items match your filters." />;
      return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredNews.map((item, i) => (
            <NewsCard
              key={item.id || i}
              item={item}
              index={i}
              onReadLater={() => handleReadLater({ ...item, type: 'news' })}
              isSaved={readLater.isItemSaved(item.id)}
            />
          ))}
        </div>
      );
    }

    return null;
  };

  return (
    <div className="min-h-screen bg-navy-900">
      <Header
        searchQuery={searchQuery}
        onSearchChange={setSearchQuery}
        stats={stats}
        lastFetched={lastFetched}
        onRunPipeline={refetch}
      />
      <div className="sticky top-[57px] z-40 bg-navy-900/95 backdrop-blur-sm border-b border-gray-800/50">
        <div className="max-w-7xl mx-auto px-4">
          <TabNav
            activeTab={activeTab}
            onTabChange={setActiveTab}
            counts={tabCounts}
          />
          <div className="flex flex-wrap items-center gap-2 pb-2">
            <TopicFilter activeTopic={activeTopic} onTopicChange={setActiveTopic} />
            <div className="hidden sm:block w-px h-6 bg-gray-700/50 mx-1" />
            <DateFilter dateFilter={dateFilter} onDateFilterChange={setDateFilter} />
          </div>
        </div>
      </div>
      <main className="max-w-7xl mx-auto px-4 py-6">
        {renderContent()}
      </main>
    </div>
  );
}

function EmptyState({ message }) {
  return (
    <div className="text-center py-20">
      <div className="text-5xl mb-4">🔍</div>
      <p className="text-gray-400 text-lg">{message}</p>
      <p className="text-gray-600 text-sm mt-2">Try adjusting your search or filters.</p>
    </div>
  );
}
