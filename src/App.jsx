import React, { useEffect, useMemo, useState } from 'react';
import {
  ArrowLeft,
  Bot,
  Boxes,
  BriefcaseBusiness,
  Calendar,
  Check,
  Coins,
  Edit3,
  Eye,
  Gem,
  Home,
  ImagePlus,
  Lock,
  LogIn,
  LogOut,
  Mail,
  Map as MapIcon,
  Package,
  Plus,
  RefreshCw,
  RotateCw,
  Search,
  Settings,
  Shirt,
  Sparkles,
  ListTree,
  Trash2,
  Upload,
  UserPlus,
  Watch,
  X,
} from 'lucide-react';

const topHalls = [
  {
    id: 'life',
    label: '生活馆',
    mapLabel: '日常使用',
    icon: Home,
    position: { left: '24%', top: '24%' },
    matcher: ['衣', '裤', '鞋', 'aj', 'dunk', 'nb', '香水', '美妆', '运动', '日用', '水杯', '伞'],
  },
  {
    id: 'digital',
    label: '数码馆',
    mapLabel: '设备与工具',
    icon: Watch,
    position: { left: '69%', top: '24%' },
    matcher: ['mac', 'iphone', 'ipad', 'airpods', 'beats', '电脑', '手机', '耳机', '相机', '键盘', '鼠标'],
  },
  {
    id: 'collection',
    label: '收藏馆',
    mapLabel: '热爱收藏',
    icon: Gem,
    position: { left: '25%', top: '62%' },
    matcher: ['收藏', '手办', '模型', '卡', '球衣', '海报', '徽章', '限定'],
  },
  {
    id: 'memory',
    label: '记忆馆',
    mapLabel: '人生纪念',
    icon: Sparkles,
    position: { left: '72%', top: '61%' },
    matcher: ['票', '信', '证书', '毕业', '录取', '礼物', '照片', '纪念', '奖状'],
  },
  {
    id: 'asset',
    label: '资产馆',
    mapLabel: '重要资产',
    icon: BriefcaseBusiness,
    position: { left: '50%', top: '77%' },
    matcher: ['房', '车', '金', '首饰', '钻', '保险', '资产', '合同', '产权'],
  },
];

const lifeSpaces = [
  {
    id: 'wardrobe',
    label: '衣橱间',
    icon: Shirt,
    position: { left: '23%', top: '24%' },
    matcher: ['衣', '裤', '衬衫', '外套', '卫衣', '裙', '帽'],
  },
  {
    id: 'shoes',
    label: '鞋墙',
    icon: Package,
    position: { left: '49%', top: '24%' },
    matcher: ['鞋', 'aj', 'dunk', 'nb', 'nike', 'adidas', '靴'],
  },
  {
    id: 'beauty',
    label: '美妆台',
    icon: Sparkles,
    position: { left: '78%', top: '24%' },
    matcher: ['美妆', '香水', '口红', '护肤', '镜', '粉底'],
  },
  {
    id: 'daily',
    label: '日用柜',
    icon: Boxes,
    position: { left: '22%', top: '67%' },
    matcher: ['日用', '水杯', '伞', '钥匙', '收纳', '杯', '包'],
  },
  {
    id: 'sports',
    label: '运动角',
    icon: Gem,
    position: { left: '56%', top: '69%' },
    matcher: ['运动', '球', '瑜伽', '哑铃', '拍', '跑步'],
  },
  {
    id: 'other',
    label: '其他',
    icon: Boxes,
    position: { left: '81%', top: '66%' },
    matcher: [],
  },
];

const hallSpaces = {
  life: lifeSpaces,
  digital: [
    {
      id: 'electronics',
      label: '电子产品',
      icon: Watch,
      position: { left: '24%', top: '30%' },
      matcher: ['mac', 'iphone', 'ipad', 'airpods', 'beats', '电脑', '手机', '耳机', '相机', '键盘', '鼠标', '平板'],
    },
    {
      id: 'game_storage',
      label: '游戏存储',
      icon: Package,
      position: { left: '58%', top: '32%' },
      matcher: ['steam', 'ps5', 'switch', '游戏', '卡带', '手柄', '主机', '硬盘', '存储'],
    },
    {
      id: 'other',
      label: '其他',
      icon: Boxes,
      position: { left: '78%', top: '67%' },
      matcher: [],
    },
  ],
  collection: [
    {
      id: 'sneakers',
      label: '球鞋',
      icon: Package,
      position: { left: '20%', top: '28%' },
      matcher: ['鞋', '球鞋', 'aj', 'dunk', 'nb', 'nike', 'adidas', 'yeezy'],
    },
    {
      id: 'jerseys',
      label: '球衣',
      icon: Shirt,
      position: { left: '46%', top: '25%' },
      matcher: ['球衣', '皇马', '巴萨', '曼联', 'nba', 'jersey'],
    },
    {
      id: 'figures',
      label: '手办',
      icon: Gem,
      position: { left: '73%', top: '28%' },
      matcher: ['手办', '模型', '雕像', 'figma', '黏土人'],
    },
    {
      id: 'designer_toys',
      label: '潮玩',
      icon: Sparkles,
      position: { left: '36%', top: '68%' },
      matcher: ['潮玩', '盲盒', '泡泡玛特', 'labubu', 'molly', '玩具'],
    },
    {
      id: 'other',
      label: '其他',
      icon: Boxes,
      position: { left: '72%', top: '67%' },
      matcher: [],
    },
  ],
  memory: [
    {
      id: 'gift_box',
      label: '礼物盒',
      icon: Sparkles,
      position: { left: '18%', top: '28%' },
      matcher: ['礼物', '生日', '纪念日', '送的'],
    },
    {
      id: 'letters',
      label: '信件夹',
      icon: Package,
      position: { left: '42%', top: '24%' },
      matcher: ['信', '信件', '明信片', '贺卡', '卡片'],
    },
    {
      id: 'tickets',
      label: '票据墙',
      icon: Calendar,
      position: { left: '70%', top: '27%' },
      matcher: ['票', '电影票', '演唱会', '门票', '车票', '机票', '票据'],
    },
    {
      id: 'growth_archive',
      label: '成长档案',
      icon: Boxes,
      position: { left: '24%', top: '67%' },
      matcher: ['毕业', '录取', '证书', '奖状', '论文', '档案'],
    },
    {
      id: 'moments',
      label: '重要时刻',
      icon: Gem,
      position: { left: '56%', top: '70%' },
      matcher: ['重要', '时刻', '照片', '旅行', '纪念', '回忆'],
    },
    {
      id: 'other',
      label: '其他',
      icon: Boxes,
      position: { left: '82%', top: '66%' },
      matcher: [],
    },
  ],
  asset: [
    {
      id: 'garage',
      label: '车库',
      icon: BriefcaseBusiness,
      position: { left: '27%', top: '34%' },
      matcher: ['车', '汽车', '摩托', '电动车', '车库', '行驶证'],
    },
    {
      id: 'property',
      label: '房产',
      icon: Home,
      position: { left: '58%', top: '32%' },
      matcher: ['房', '房产', '产权', '合同', '不动产', '住宅'],
    },
    {
      id: 'other',
      label: '其他',
      icon: Boxes,
      position: { left: '78%', top: '67%' },
      matcher: [],
    },
  ],
};

const hallMapImages = {
  life: '/ownly-map-life.png',
  digital: '/ownly-map-digital.png',
  collection: '/ownly-map-collection.png',
  memory: '/ownly-map-memory.png',
  asset: '/ownly-map-asset.png',
};

const defaultConfig = {
  apiKey: '',
  baseUrl: 'https://dashscope.aliyuncs.com/api/v1',
  modelName: 'qwen-image-2.0',
};

const emptyForm = {
  name: '',
  purchase_date: '',
  amount: '',
  story: '',
  extra_info: '',
  purchase_source: '',
  image: null,
};

const emptyAuthForm = {
  email: '',
  password: '',
};

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [authMode, setAuthMode] = useState('login');
  const [authForm, setAuthForm] = useState(emptyAuthForm);
  const [authError, setAuthError] = useState('');
  const [view, setView] = useState('top');
  const [activeHall, setActiveHall] = useState(null);
  const [activeSpace, setActiveSpace] = useState(null);
  const [listHallId, setListHallId] = useState('all');
  const [listSpaceId, setListSpaceId] = useState('all');
  const [items, setItems] = useState([]);
  const [summary, setSummary] = useState({ item_count: 0, total_amount: '0.00' });
  const [query, setQuery] = useState('');
  const [config, setConfig] = useState(() => {
    try {
      return { ...defaultConfig, ...JSON.parse(localStorage.getItem('ownly_agent_config') || '{}') };
    } catch {
      return defaultConfig;
    }
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [detailItem, setDetailItem] = useState(null);
  const [formMode, setFormMode] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [editingItem, setEditingItem] = useState(null);
  const [generationSession, setGenerationSession] = useState(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [formError, setFormError] = useState('');

  useEffect(() => {
    if (isAuthenticated) {
      loadItems();
    }
  }, [isAuthenticated]);

  const visibleItems = useMemo(() => filterItems(items, query), [items, query]);
  const topStats = useMemo(() => buildStats(topHalls, visibleItems), [visibleItems]);
  const collectionTree = useMemo(() => buildCollectionTree(topHalls, hallSpaces, visibleItems), [visibleItems]);
  const selectedHall = topHalls.find((hall) => hall.id === activeHall) || topHalls[0];
  const selectedSpaces = hallSpaces[selectedHall.id] || lifeSpaces;
  const hallItems = useMemo(
    () => visibleItems.filter((item) => itemInHall(item, selectedHall, topHalls)),
    [visibleItems, selectedHall],
  );
  const hallStats = useMemo(() => buildSpaceStats(selectedSpaces, hallItems), [selectedSpaces, hallItems]);
  const selectedSpace = selectedSpaces.find((space) => space.id === activeSpace) || selectedSpaces[0];
  const shelfItems = useMemo(
    () => (view === 'shelf' ? getSpaceItems(selectedSpace, selectedSpaces, hallItems) : []),
    [view, selectedSpace, selectedSpaces, hallItems],
  );
  const shelfStats = useMemo(() => summarizeItems(shelfItems), [shelfItems]);

  const isHallLevel = view === 'hall' || view === 'shelf';
  const currentMap =
    view === 'list'
      ? '/ownly-beads-home.png'
      : isHallLevel
        ? hallMapImages[selectedHall.id] || '/ownly-map-life.png'
        : '/ownly-map-top.png';
  const currentNodes = view === 'hall' ? selectedSpaces : topHalls;
  const currentStats = view === 'hall' ? hallStats : topStats;
  const title = view === 'list' ? '藏品列表' : view === 'shelf' ? selectedSpace.label : view === 'hall' ? selectedHall.label : 'Ownly';
  const subtitle =
    view === 'list'
      ? '按场馆层级查看所有藏品。'
      : view === 'shelf'
      ? `${selectedSpace.label}展览房间`
      : view === 'hall'
        ? `${selectedHall.mapLabel}的二级空间。`
        : '点击场馆，进入你的拼豆人生家园。';
  const selectedListHall = collectionTree.find((hall) => hall.id === listHallId);
  const selectedListSpace = selectedListHall?.spaces.find((space) => space.id === listSpaceId);
  const listItems = selectedListSpace
    ? selectedListSpace.items
    : selectedListHall
      ? selectedListHall.items
      : visibleItems;
  const listStats = summarizeItems(listItems);

  const loadItems = async () => {
    setIsLoading(true);
    setError('');
    try {
      const response = await fetch('/api/items');
      const data = await readApiResponse(response, '读取物品失败');
      setItems(data.items || []);
      setSummary(data.summary || { item_count: 0, total_amount: '0.00' });
    } catch (err) {
      setError(err.message || '读取物品失败，请确认后端服务已启动。');
    } finally {
      setIsLoading(false);
    }
  };

  const openNode = (node) => {
    if (view === 'top') {
      setActiveHall(node.id);
      setActiveSpace(null);
      setView('hall');
      return;
    }
    setActiveSpace(node.id);
    setView('shelf');
  };

  const openMapView = () => {
    setListHallId('all');
    setListSpaceId('all');
    setView(activeHall ? 'hall' : 'top');
  };

  const openListView = () => {
    setView('list');
  };

  const updateConfig = (field, value) => {
    setConfig((current) => ({ ...current, [field]: value }));
  };

  const saveConfig = (event) => {
    event.preventDefault();
    localStorage.setItem('ownly_agent_config', JSON.stringify(config));
  };

  const updateAuthForm = (field, value) => {
    setAuthForm((current) => ({ ...current, [field]: value }));
  };

  const submitAuth = async (event) => {
    event.preventDefault();
    setAuthError('');
    const endpoint = authMode === 'register' ? '/api/auth/register' : '/api/auth/login';
    setIsAuthenticated(true);
    if (!authForm.email.trim()) {
      return;
    }
    fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(authForm),
    }).catch(() => {
      setAuthError('开发模式：后端未响应，已直接进入。');
    });
  };

  const confirmReturnToLogin = () => {
    const confirmed = window.confirm('确定返回登录界面吗？');
    if (!confirmed) return;
    setIsAuthenticated(false);
    setView('top');
    setActiveHall(null);
    setActiveSpace(null);
    setDetailItem(null);
    setFormMode(null);
    setGenerationSession(null);
  };

  const openAddForm = () => {
    setForm(emptyForm);
    setEditingItem(null);
    setGenerationSession(null);
    setFormError('');
    setFormMode('add');
  };

  const openEditForm = (item) => {
    setEditingItem(item);
    setGenerationSession(null);
    setFormError('');
    setForm({
      name: item.name || '',
      purchase_date: (item.purchase_date || '').slice(0, 10),
      amount: item.amount || '',
      story: item.story || '',
      extra_info: item.extra_info || '',
      purchase_source: item.purchase_source || '',
      image: null,
    });
    setFormMode('edit');
  };

  const closeForm = async () => {
    if (generationSession?.id && formMode === 'add') {
      await discardGenerationSession(generationSession.id);
    }
    setFormMode(null);
    setEditingItem(null);
    setGenerationSession(null);
    setFormError('');
    setIsGenerating(false);
    setForm(emptyForm);
  };

  const updateForm = (field, value) => {
    setForm((current) => ({ ...current, [field]: value }));
  };

  const submitAddForm = async (event) => {
    event.preventDefault();
    setFormError('');
    setIsGenerating(true);
    try {
      const payload = new FormData();
      payload.append('name', form.name.trim());
      payload.append('purchase_date', form.purchase_date);
      payload.append('amount', form.amount);
      payload.append('style', 'beads');
      payload.append('extra_info', form.extra_info);
      payload.append('story', form.story);
      payload.append('purchase_source', form.purchase_source);
      payload.append('hall_id', selectedHall.id);
      payload.append('space_id', selectedSpace.id);
      if (form.image) {
        payload.append('image', form.image);
      }

      const response = await fetch('/api/items/generation-sessions', {
        method: 'POST',
        body: payload,
      });
      const data = await readApiResponse(response, '生成物品图失败');
      setGenerationSession(data.session);
    } catch (err) {
      setFormError(err.message || '生成物品图失败');
    } finally {
      setIsGenerating(false);
    }
  };

  const regeneratePreview = async () => {
    if (!generationSession?.id) return;
    setFormError('');
    setIsGenerating(true);
    try {
      const response = await fetch(`/api/items/generation-sessions/${generationSession.id}/regenerate`, {
        method: 'POST',
      });
      const data = await readApiResponse(response, '重新生成失败');
      setGenerationSession(data.session);
    } catch (err) {
      setFormError(err.message || '重新生成失败');
    } finally {
      setIsGenerating(false);
    }
  };

  const confirmGeneratedItem = async () => {
    if (!generationSession?.id) return;
    setFormError('');
    setIsGenerating(true);
    try {
      const response = await fetch(`/api/items/generation-sessions/${generationSession.id}/confirm`, {
        method: 'POST',
      });
      const data = await readApiResponse(response, '保存物品失败');
      setItems((current) => [data.item, ...current.filter((item) => item.id !== data.item.id)]);
      setSummary(data.summary || summary);
      setFormMode(null);
      setGenerationSession(null);
      setForm(emptyForm);
    } catch (err) {
      setFormError(err.message || '保存物品失败');
    } finally {
      setIsGenerating(false);
    }
  };

  const submitEditForm = async (event) => {
    event.preventDefault();
    if (!editingItem) return;
    setFormError('');
    setIsGenerating(true);
    try {
      const response = await fetch(`/api/items/${editingItem.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: form.name.trim(),
          purchase_date: form.purchase_date || null,
          amount: form.amount || null,
          story: form.story,
          extra_info: form.extra_info,
          purchase_source: form.purchase_source,
        }),
      });
      const data = await readApiResponse(response, '更新物品失败');
      setItems((current) => current.map((item) => (item.id === data.item.id ? data.item : item)));
      setSummary(data.summary || summary);
      setFormMode(null);
      setEditingItem(null);
      setForm(emptyForm);
    } catch (err) {
      setFormError(err.message || '更新物品失败');
    } finally {
      setIsGenerating(false);
    }
  };

  const deleteItem = async (item) => {
    const confirmed = window.confirm(`确定删除「${item.name}」吗？`);
    if (!confirmed) return;
    setError('');
    try {
      const response = await fetch(`/api/items/${item.id}`, { method: 'DELETE' });
      const data = await readApiResponse(response, '删除物品失败');
      setItems((current) => current.filter((candidate) => candidate.id !== item.id));
      setSummary(data.summary || summary);
      if (detailItem?.id === item.id) {
        setDetailItem(null);
      }
    } catch (err) {
      setError(err.message || '删除物品失败');
    }
  };

  const discardGenerationSession = async (sessionId) => {
    try {
      await fetch(`/api/items/generation-sessions/${sessionId}`, { method: 'DELETE' });
    } catch {
      // 关闭弹窗时清理失败不影响前端继续操作。
    }
  };

  if (!isAuthenticated) {
    return (
      <main className="auth-page">
        <img className="auth-background" src="/ownly-beads-home.png" alt="Ownly 拼豆家园入口" />
        <div className="auth-shade" />
        <section className="auth-shell" aria-label="Ownly 登录注册">
          <div className="auth-copy">
            <span className="auth-mark"><Home size={20} /></span>
            <p>Ownly</p>
            <h1>收藏你拥有的一切</h1>
            <span>进入你的个人数字博物馆。</span>
          </div>

          <form className="auth-panel" onSubmit={submitAuth} noValidate>
            <div className="auth-tabs" role="tablist" aria-label="登录注册切换">
              <button
                type="button"
                className={authMode === 'login' ? 'active' : ''}
                onClick={() => setAuthMode('login')}
              >
                登录
              </button>
              <button
                type="button"
                className={authMode === 'register' ? 'active' : ''}
                onClick={() => setAuthMode('register')}
              >
                注册
              </button>
            </div>
            <div className="auth-title">
              <p>{authMode === 'login' ? 'Welcome Back' : 'Create Account'}</p>
              <h2>{authMode === 'login' ? '登录 Ownly' : '注册 Ownly'}</h2>
            </div>
            <label className="auth-field">
              <span>邮箱</span>
              <div>
                <Mail size={17} />
                <input
                  type="text"
                  value={authForm.email}
                  placeholder="you@example.com"
                  onChange={(event) => updateAuthForm('email', event.target.value)}
                />
              </div>
            </label>
            <label className="auth-field">
              <span>密码</span>
              <div>
                <Lock size={17} />
                <input
                  type="password"
                  value={authForm.password}
                  placeholder="开发阶段可随意填写"
                  onChange={(event) => updateAuthForm('password', event.target.value)}
                />
              </div>
            </label>
            {authError ? <p className="auth-error">{authError}</p> : null}
            <button className="auth-submit" type="submit">
              {authMode === 'login' ? <LogIn size={17} /> : <UserPlus size={17} />}
              {authMode === 'login' ? '进入博物馆' : '注册并进入'}
            </button>
          </form>
        </section>
      </main>
    );
  }

  if (view === 'settings') {
    const backView = activeHall ? 'hall' : 'top';
    return (
      <main className="settings-page">
        <div className="settings-shell">
          <button className="back-link" type="button" onClick={() => setView(backView)}>
            <ArrowLeft size={17} />
            返回地图
          </button>
          <section className="settings-panel" aria-label="助手配置">
            <p className="kicker">Assistant Settings</p>
            <h1>助手配置</h1>
            <form className="settings-form" onSubmit={saveConfig}>
              <label>
                <span>API-Key</span>
                <input
                  type="password"
                  value={config.apiKey}
                  placeholder="sk-..."
                  onChange={(event) => updateConfig('apiKey', event.target.value)}
                />
              </label>
              <label>
                <span>base_url</span>
                <input
                  type="text"
                  value={config.baseUrl}
                  onChange={(event) => updateConfig('baseUrl', event.target.value)}
                />
              </label>
              <label>
                <span>model_name</span>
                <input
                  type="text"
                  value={config.modelName}
                  onChange={(event) => updateConfig('modelName', event.target.value)}
                />
              </label>
              <button className="gold-button" type="submit">保存配置</button>
            </form>
          </section>
        </div>
      </main>
    );
  }

  return (
    <main className="map-app">
      <img
        className="map-background"
        src={currentMap}
        alt={view === 'list' ? 'Ownly 藏品列表背景' : view === 'hall' ? `${selectedHall.label}二级拼豆地图` : 'Ownly 一级拼豆地图'}
      />
      <div className="map-shade" />

      {view !== 'shelf' ? (
        <nav className="view-switcher" aria-label="视图切换">
          <button
            className={view !== 'list' ? 'active' : ''}
            type="button"
            aria-label="地图视图"
            onClick={openMapView}
          >
            <MapIcon size={18} />
            <span>地图</span>
          </button>
          <button
            className={view === 'list' ? 'active' : ''}
            type="button"
            aria-label="列表视图"
            onClick={openListView}
          >
            <ListTree size={18} />
            <span>列表</span>
          </button>
        </nav>
      ) : null}

      <header className="map-topbar">
        <div className="brand-lockup">
          <span className="brand-gem"><Home size={18} /></span>
          <div>
            <strong>{title}</strong>
            <span>{subtitle}</span>
          </div>
        </div>
        <div className="map-actions">
          {view === 'hall' ? (
            <button
              className="icon-text-button"
              type="button"
              onClick={() => {
                setActiveHall(null);
                setActiveSpace(null);
                setView('top');
              }}
            >
              <ArrowLeft size={17} />
              一级地图
            </button>
          ) : null}
          <button className="icon-button-map" type="button" aria-label="返回登录" onClick={confirmReturnToLogin}>
            <LogOut size={18} />
          </button>
          <button className="icon-button-map" type="button" aria-label="设置" onClick={() => setView('settings')}>
            <Settings size={18} />
          </button>
        </div>
      </header>

      <section className="map-controls" aria-label="物品搜索与刷新">
        <label className="map-search">
          <Search size={18} />
          <input
            type="text"
            value={query}
            placeholder="搜索物品"
            onChange={(event) => setQuery(event.target.value)}
          />
        </label>
        <button className="refresh-button" type="button" onClick={loadItems}>
          <RefreshCw size={17} className={isLoading ? 'spin' : ''} />
          刷新
        </button>
      </section>

      {error ? <p className="map-error">{error}</p> : null}

      {view === 'list' ? (
        <section className="collection-list-view" aria-label="分级藏品列表">
          <aside className="list-rail" aria-label="藏品层级">
            <button
              className={`list-root ${listHallId === 'all' ? 'active' : ''}`}
              type="button"
              onClick={() => {
                setListHallId('all');
                setListSpaceId('all');
              }}
            >
              <span>全部藏品</span>
              <strong>{visibleItems.length} 件</strong>
            </button>

            <div className="list-tree">
              {collectionTree.map((hall) => {
                const HallIcon = hall.icon;
                const hallActive = listHallId === hall.id;
                return (
                  <div className="list-tree-group" key={hall.id}>
                    <button
                      className={`list-hall-node ${hallActive && listSpaceId === 'all' ? 'active' : ''}`}
                      type="button"
                      onClick={() => {
                        setListHallId(hall.id);
                        setListSpaceId('all');
                      }}
                    >
                      <HallIcon size={17} />
                      <span>{hall.label}</span>
                      <em>{hall.items.length}</em>
                    </button>
                    <div className="list-space-nodes">
                      {hall.spaces.map((space) => (
                        <button
                          className={`list-space-node ${hallActive && listSpaceId === space.id ? 'active' : ''}`}
                          type="button"
                          onClick={() => {
                            setListHallId(hall.id);
                            setListSpaceId(space.id);
                          }}
                          key={`${hall.id}-${space.id}`}
                        >
                          <span>{space.label}</span>
                          <em>{space.items.length}</em>
                        </button>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </aside>

          <div className="list-stage">
            <div className="list-stage-heading">
              <div>
                <p>Ownly Archive</p>
                <h2>{selectedListSpace?.label || selectedListHall?.label || '全部藏品'}</h2>
              </div>
              <dl>
                <div>
                  <dt>物品</dt>
                  <dd>{listStats.count} 件</dd>
                </div>
                <div>
                  <dt>价值</dt>
                  <dd>{formatCurrency(listStats.amount)}</dd>
                </div>
              </dl>
            </div>

            {listItems.length ? (
              <div className="collection-rows">
                {listItems.map((item) => (
                  <article className="collection-row" key={item.id}>
                    <div className="collection-thumb">
                      {getDisplayImage(item) ? <img src={getDisplayImage(item)} alt={item.name} /> : <Package size={28} />}
                    </div>
                    <div className="collection-row-main">
                      <div className="collection-row-title">
                        <h3>{item.name}</h3>
                        <span>{getItemLocationLabel(item, topHalls, hallSpaces)}</span>
                      </div>
                      <p>{getStory(item)}</p>
                      <div className="collection-row-meta">
                        <span><Calendar size={14} />{formatDate(item.purchase_date)}</span>
                        <span><Coins size={14} />{formatCurrency(item.amount)}</span>
                      </div>
                    </div>
                    <button className="detail-button" type="button" onClick={() => setDetailItem(item)}>
                      <Eye size={16} />
                      详细信息
                    </button>
                  </article>
                ))}
              </div>
            ) : (
              <div className="list-empty">
                <Package size={34} />
                <p>当前层级暂无藏品。</p>
              </div>
            )}
          </div>
        </section>
      ) : view === 'shelf' ? (
        <section className="exhibit-room" aria-label={`${selectedSpace.label}物品陈列`}>
          <div className="room-glow left" aria-hidden="true" />
          <div className="room-glow right" aria-hidden="true" />
          <div className="exhibit-heading">
            <div className="exhibit-title">
              <p>Ownly Exhibit</p>
              <h2>{selectedSpace.label}</h2>
            </div>
            <div className="exhibit-heading-actions">
              <dl>
                <div>
                  <dt>物品</dt>
                  <dd>{shelfStats.count} 件</dd>
                </div>
                <div>
                  <dt>价值</dt>
                  <dd>{formatCurrency(shelfStats.amount)}</dd>
                </div>
              </dl>
              <button className="exhibit-close" type="button" aria-label="关闭展览栏" onClick={() => setView('hall')}>
                <X size={18} />
              </button>
            </div>
          </div>

          {shelfItems.length ? (
            <>
              <div className="exhibit-tool-row">
                <button className="gold-button exhibit-add-button" type="button" onClick={openAddForm}>
                  <Plus size={17} />
                  添加物品
                </button>
              </div>
              <div className="exhibit-grid">
                {shelfItems.map((item) => (
                  <article className="exhibit-frame" key={item.id}>
                    <div className="frame-actions">
                      <button type="button" aria-label={`编辑${item.name}`} onClick={() => openEditForm(item)}>
                        <Edit3 size={16} />
                      </button>
                      <button type="button" aria-label={`删除${item.name}`} onClick={() => deleteItem(item)}>
                        <Trash2 size={16} />
                      </button>
                    </div>
                    <div className="frame-image">
                      {getDisplayImage(item) ? <img src={getDisplayImage(item)} alt={item.name} /> : <Package size={38} />}
                    </div>
                    <div className="frame-copy">
                      <div className="frame-meta">
                        <span><Calendar size={14} />{formatDate(item.purchase_date)}</span>
                        <span><Coins size={14} />{formatCurrency(item.amount)}</span>
                      </div>
                      <h3>{item.name}</h3>
                      <p>{getStory(item)}</p>
                      <button className="detail-button" type="button" onClick={() => setDetailItem(item)}>
                        <Eye size={16} />
                        详细信息
                      </button>
                    </div>
                  </article>
                ))}
              </div>
            </>
          ) : (
            <div className="exhibit-empty">
              <div className="empty-pedestal" aria-hidden="true">
                <ImagePlus size={36} />
              </div>
              <div className="empty-copy">
                <span>Empty Showcase</span>
                <h3>这个橱窗还在等待第一件物品</h3>
                <p>把照片、故事和购买时间放进来，它会成为这个空间里的第一件拼豆藏品。</p>
              </div>
              <button className="gold-button exhibit-add-button" type="button" onClick={openAddForm}>
                <Plus size={17} />
                添加物品
              </button>
            </div>
          )}
        </section>
      ) : (
        <section className="map-hotspots" aria-label={view === 'hall' ? `${selectedHall.label}二级空间` : '一级场馆'}>
          {currentNodes.map((node) => {
            const Icon = node.icon;
            const stat = currentStats[node.id] || emptyStat();
            return (
              <button
                className={`hall-marker ${activeHall === node.id ? 'active' : ''}`}
                type="button"
                style={node.position}
                onClick={() => openNode(node)}
                key={node.id}
              >
                <Icon size={18} />
                <strong>{node.label}</strong>
                <span>{stat.count} 件 · {formatCurrency(stat.amount)}</span>
              </button>
            );
          })}
        </section>
      )}

      {view !== 'list' && view !== 'shelf' ? (
        <aside className="assistant-dock" aria-label="Ownly 助手占位">
          <div className="assistant-head">
            <Bot size={18} />
            <strong>Ownly 助手</strong>
          </div>
          <p>后续可在这里询问“我有哪些物品”“今天用什么”“哪些东西重复了”。</p>
          <div className="assistant-input">先占位，暂未接入对话</div>
        </aside>
      ) : null}

      <footer className="map-footer" aria-label="全局物品概览">
        <span>{summary.item_count || 0} 件物品</span>
        <span>{formatCurrency(summary.total_amount)} 总价值</span>
      </footer>

      {detailItem ? (
        <div className="detail-backdrop" role="presentation">
          <section className="detail-panel" role="dialog" aria-modal="true" aria-label={`${detailItem.name}详细信息`}>
            <button className="detail-close" type="button" aria-label="关闭详细信息" onClick={() => setDetailItem(null)}>
              <X size={18} />
            </button>
            <div className="detail-real-image">
              {detailItem.source_image_path ? (
                <img src={detailItem.source_image_path} alt={`${detailItem.name}真实图片`} />
              ) : (
                <Package size={34} />
              )}
            </div>
            <div className="detail-copy">
              <p>Item Detail</p>
              <h2>{detailItem.name}</h2>
              <dl>
                <div>
                  <dt>藏品编号</dt>
                  <dd>{detailItem.item_code || `#${detailItem.id}`}</dd>
                </div>
                <div>
                  <dt>购买时间</dt>
                  <dd>{formatDate(detailItem.purchase_date)}</dd>
                </div>
                <div>
                  <dt>价值</dt>
                  <dd>{formatCurrency(detailItem.amount)}</dd>
                </div>
                <div>
                  <dt>购买来源</dt>
                  <dd>{detailItem.purchase_source || '未记录'}</dd>
                </div>
                <div>
                  <dt>故事</dt>
                  <dd>{getStory(detailItem)}</dd>
                </div>
                <div>
                  <dt>补充信息</dt>
                  <dd>{detailItem.extra_info || '未记录'}</dd>
                </div>
              </dl>
            </div>
          </section>
        </div>
      ) : null}

      {formMode ? (
        <div className="detail-backdrop" role="presentation">
          <section className="item-form-panel" role="dialog" aria-modal="true" aria-label={formMode === 'add' ? '添加物品' : '编辑物品'}>
            <button className="detail-close" type="button" aria-label="关闭" onClick={closeForm}>
              <X size={18} />
            </button>
            <div className="form-title">
              <p>{formMode === 'add' ? 'New Bead Item' : 'Edit Item'}</p>
              <h2>{formMode === 'add' ? '添加物品' : '编辑物品'}</h2>
            </div>

            {generationSession ? (
              <div className="generation-preview">
                <div className="preview-image">
                  {generationSession.generated_image_path ? (
                    <img src={`${generationSession.generated_image_path}?t=${Date.now()}`} alt={`${generationSession.name}拼豆图`} />
                  ) : (
                    <RefreshCw className={isGenerating ? 'spin' : ''} size={34} />
                  )}
                </div>
                <div className="preview-copy">
                  <span>拼豆风预览</span>
                  <h3>{generationSession.name}</h3>
                  <p>确认后才会保存入库；重新生成只保留你最后确认的那一张图。</p>
                  {formError ? <strong>{formError}</strong> : null}
                  <div className="preview-actions">
                    <button type="button" onClick={confirmGeneratedItem} disabled={isGenerating}>
                      <Check size={17} />
                      确认保存
                    </button>
                    <button type="button" onClick={regeneratePreview} disabled={isGenerating}>
                      <RotateCw size={17} className={isGenerating ? 'spin' : ''} />
                      重新生成
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <form className="item-form" onSubmit={formMode === 'add' ? submitAddForm : submitEditForm}>
                <label>
                  <span>名称</span>
                  <input value={form.name} required onChange={(event) => updateForm('name', event.target.value)} />
                </label>
                <div className="form-row">
                  <label>
                    <span>购买日期</span>
                    <input
                      type="date"
                      value={form.purchase_date}
                      onChange={(event) => updateForm('purchase_date', event.target.value)}
                    />
                  </label>
                  <label>
                    <span>金额</span>
                    <input
                      type="number"
                      min="0"
                      step="0.01"
                      value={form.amount}
                      onChange={(event) => updateForm('amount', event.target.value)}
                    />
                  </label>
                </div>
                <label>
                  <span>故事</span>
                  <textarea value={form.story} rows={3} onChange={(event) => updateForm('story', event.target.value)} />
                </label>
                <label>
                  <span>购买来源</span>
                  <input value={form.purchase_source} onChange={(event) => updateForm('purchase_source', event.target.value)} />
                </label>
                <label>
                  <span>补充信息</span>
                  <textarea value={form.extra_info} rows={2} onChange={(event) => updateForm('extra_info', event.target.value)} />
                </label>
                {formMode === 'add' ? (
                  <label className="upload-field">
                    <span>原始图片</span>
                    <input
                      type="file"
                      accept="image/*"
                      required
                      onChange={(event) => updateForm('image', event.target.files?.[0] || null)}
                    />
                    <em><Upload size={16} />{form.image ? form.image.name : '选择图片后生成统一拼豆风物品图'}</em>
                  </label>
                ) : null}
                {formError ? <p className="form-error">{formError}</p> : null}
                <button className="gold-button form-submit" type="submit" disabled={isGenerating}>
                  {formMode === 'add' ? <Sparkles size={17} /> : <Check size={17} />}
                  {isGenerating ? '处理中...' : formMode === 'add' ? '保存并生成物品图' : '保存修改'}
                </button>
              </form>
            )}
          </section>
        </div>
      ) : null}
    </main>
  );
}

function filterItems(items, query) {
  const keyword = query.trim().toLowerCase();
  if (!keyword) return items;
  return items.filter((item) => {
    const haystack = [item.item_code, item.name, item.extra_info, item.story, item.purchase_source, item.style, item.purchase_date]
      .filter(Boolean)
      .join(' ')
      .toLowerCase();
    return haystack.includes(keyword);
  });
}

function buildStats(nodes, items) {
  return nodes.reduce((result, node) => {
    const matched = items.filter((item) => itemInHall(item, node, nodes));
    result[node.id] = summarizeItems(matched);
    return result;
  }, {});
}

function buildSpaceStats(nodes, items) {
  const result = {};
  const matchedIds = new Set();
  nodes.forEach((node) => {
    if (node.id === 'other') return;
    const matched = items.filter((item) => itemInSpace(item, node));
    matched.forEach((item) => matchedIds.add(item.id));
    result[node.id] = summarizeItems(matched);
  });
  result.other = summarizeItems(items.filter((item) => item.space_id === 'other' || !matchedIds.has(item.id)));
  return result;
}

function buildCollectionTree(halls, spacesByHall, items) {
  return halls.map((hall) => {
    const hallItems = items.filter((item) => itemInHall(item, hall, halls));
    const spaces = spacesByHall[hall.id] || [];
    return {
      ...hall,
      items: hallItems,
      spaces: spaces.map((space) => ({
        ...space,
        items: getSpaceItems(space, spaces, hallItems),
      })),
    };
  });
}

function itemInHall(item, hall, halls) {
  if (item.hall_id) {
    return item.hall_id === hall.id;
  }

  if (itemMatches(item, hall.matcher)) {
    return true;
  }

  if (hall.id !== 'life') {
    return false;
  }

  return !halls.some((candidate) => candidate.id !== 'life' && itemMatches(item, candidate.matcher));
}

function itemInSpace(item, space) {
  if (item.space_id) {
    return item.space_id === space.id;
  }

  if (space.id === 'other') {
    return false;
  }

  return itemMatches(item, space.matcher);
}

function itemMatches(item, keywords) {
  if (!keywords?.length) return false;
  const haystack = [item.name, item.extra_info, item.story, item.purchase_source]
    .filter(Boolean)
    .join(' ')
    .toLowerCase();
  return keywords.some((keyword) => haystack.includes(keyword.toLowerCase()));
}

function getSpaceItems(space, spaces, items) {
  if (space.id !== 'other') {
    return items.filter((item) => itemInSpace(item, space));
  }
  const otherMatchers = spaces
    .filter((candidate) => candidate.id !== 'other')
    .flatMap((candidate) => candidate.matcher);
  return items.filter((item) => item.space_id === 'other' || (!item.space_id && !itemMatches(item, otherMatchers)));
}

function getDisplayImage(item) {
  return item.generated_image_path || item.image_path || item.source_image_path;
}

function getStory(item) {
  return item.story || item.extra_info || '暂无故事';
}

function getItemLocationLabel(item, halls, spacesByHall) {
  const hall = halls.find((candidate) => itemInHall(item, candidate, halls)) || halls[0];
  const spaces = spacesByHall[hall.id] || [];
  const space =
    spaces.find((candidate) => item.space_id && item.space_id === candidate.id) ||
    spaces.find((candidate) => candidate.id !== 'other' && itemInSpace(item, candidate)) ||
    spaces.find((candidate) => candidate.id === 'other');
  return [hall?.label, space?.label].filter(Boolean).join(' / ');
}

function formatDate(value) {
  if (!value) {
    return '未记录时间';
  }
  return value.slice(0, 10);
}

function summarizeItems(items) {
  return {
    count: items.length,
    amount: items.reduce((sum, item) => sum + Number(item.amount || 0), 0),
  };
}

function emptyStat() {
  return { count: 0, amount: 0 };
}

function formatCurrency(value) {
  const amount = Number(value || 0);
  if (!Number.isFinite(amount)) {
    return '¥0';
  }
  return `¥${amount.toLocaleString('zh-CN', { maximumFractionDigits: 2 })}`;
}

async function readApiResponse(response, fallbackMessage) {
  const text = await response.text();
  let data = null;

  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }

  if (!response.ok) {
    throw new Error(data?.detail || `${fallbackMessage}（HTTP ${response.status}）`);
  }

  return data || {};
}

export default App;
